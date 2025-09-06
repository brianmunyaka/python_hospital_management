import datetime
import json
import os

from Admin import Admin
from Doctor import Doctor
from Patient import Patient


DATA_DIR = "."


def _path(name):  # helper
    return os.path.join(DATA_DIR, name)


class HospitalManagementSystem:
    def __init__(self):
        self.patients = []
        self.doctors = []
        self.admins = []
        self.discharged_patients = []
        self.load_data()

    # ---------- persistence ----------
    def load_data(self):
        # patients
        try:
            with open(_path('patients.json'), 'r') as f:
                self.patients = [Patient.from_dict(d) for d in json.load(f)]
        except FileNotFoundError:
            self.patients = []

        # doctors
        try:
            with open(_path('doctors.json'), 'r') as f:
                self.doctors = [Doctor.from_dict(d) for d in json.load(f)]
        except FileNotFoundError:
            self.doctors = []

        # admins
        try:
            with open(_path('admins.json'), 'r') as f:
                self.admins = [Admin.from_dict(d) for d in json.load(f)]
        except FileNotFoundError:
            default_admin = Admin("admin1", "System Administrator", "Hospital Address", "1234567890", "admin123")
            self.admins = [default_admin]

        # discharged
        try:
            with open(_path('discharged_patients.json'), 'r') as f:
                self.discharged_patients = json.load(f)
        except FileNotFoundError:
            self.discharged_patients = []

    def save_data(self):
        with open(_path('patients.json'), 'w') as f:
            json.dump([p.to_dict() for p in self.patients], f, indent=2)

        with open(_path('doctors.json'), 'w') as f:
            json.dump([d.to_dict() for d in self.doctors], f, indent=2)

        with open(_path('admins.json'), 'w') as f:
            json.dump([a.to_dict() for a in self.admins], f, indent=2)

        with open(_path('discharged_patients.json'), 'w') as f:
            json.dump(self.discharged_patients, f, indent=2)

    # ---------- finders ----------
    def find_patient(self, patient_id):
        return next((p for p in self.patients if p.user_id == patient_id), None)

    def find_doctor(self, doctor_id):
        return next((d for d in self.doctors if d.user_id == doctor_id), None)

    # ---------- auth ----------
    def admin_login(self, admin_id, password):
        for admin in self.admins:
            if admin.user_id == admin_id and admin.password == password:
                return admin
        return None

    # ---------- admin: doctor CRUD ----------
    def register_doctor(self, doctor_id, name, address, mobile, specialization):
        if self.find_doctor(doctor_id):
            return "Doctor ID already exists."
        doctor = Doctor(doctor_id, name, address, mobile, specialization)
        self.doctors.append(doctor)
        self.save_data()
        return f"Doctor {name} registered successfully."

    def view_doctor(self, doctor_id):
        return self.find_doctor(doctor_id)

    def update_doctor(self, doctor_id, name=None, address=None, mobile=None, specialization=None):
        doctor = self.find_doctor(doctor_id)
        if not doctor:
            return "Doctor not found."
        if name:
            doctor.name = name
        if address:
            doctor.address = address
        if mobile:
            doctor.mobile = mobile
        if specialization:
            doctor.specialization = specialization
        self.save_data()
        return "Doctor information updated successfully."

    def delete_doctor(self, doctor_id):
        doctor = self.find_doctor(doctor_id)
        if not doctor:
            return "Doctor not found."
        # unassign patients
        for pid in list(doctor.assigned_patients):
            p = self.find_patient(pid)
            if p and p.assigned_doctor == doctor_id:
                p.assigned_doctor = None
        self.doctors.remove(doctor)
        self.save_data()
        return "Doctor deleted successfully."

    # ---------- admin: patient ops ----------
    def view_patient(self, patient_id):
        return self.find_patient(patient_id)

    def approve_appointment(self, patient_id, doctor_id):
        patient = self.find_patient(patient_id)
        doctor = self.find_doctor(doctor_id)
        if not patient or not doctor:
            return "Patient or doctor not found."

        # find the latest pending appointment
        latest = None
        for a in reversed(patient.appointments):
            if a.get("status") == "pending":
                latest = a
                break
        if not latest:
            return "No pending appointment to approve."

        patient.assigned_doctor = doctor_id
        patient.appointment_status = "approved"
        latest["status"] = "approved"
        latest["doctor"] = doctor_id

        if patient_id not in doctor.assigned_patients:
            doctor.assigned_patients.append(patient_id)

        # mirror in doctor's schedule
        doctor.appointments.append({
            "date": latest["date"],
            "patient": patient_id,
            "reason": latest["reason"],
            "status": "approved"
        })

        self.save_data()
        return f"Appointment approved. Patient {patient.name} assigned to Dr. {doctor.name}."

    def reject_appointment(self, patient_id, reason="Not specified"):
        patient = self.find_patient(patient_id)
        if not patient:
            return "Patient not found."
        latest = None
        for a in reversed(patient.appointments):
            if a.get("status") == "pending":
                latest = a
                break
        if not latest:
            return "No pending appointment to reject."
        latest["status"] = f"rejected: {reason}"
        patient.appointment_status = "rejected"
        self.save_data()
        return f"Appointment for {patient.name} rejected."

    def assign_doctor(self, patient_id, doctor_id):
        patient = self.find_patient(patient_id)
        doctor = self.find_doctor(doctor_id)
        if not patient or not doctor:
            return "Patient or doctor not found."
        old_id = patient.assigned_doctor
        if old_id and old_id != doctor_id:
            old_doc = self.find_doctor(old_id)
            if old_doc and patient_id in old_doc.assigned_patients:
                old_doc.assigned_patients.remove(patient_id)
        patient.assigned_doctor = doctor_id
        if patient_id not in doctor.assigned_patients:
            doctor.assigned_patients.append(patient_id)
        self.save_data()
        return f"Dr. {doctor.name} assigned to patient {patient.name}."

    def relocate_patient(self, patient_id, new_doctor_id):
        return self.assign_doctor(patient_id, new_doctor_id)

    def discharge_patient(self, patient_id):
        patient = self.find_patient(patient_id)
        if not patient:
            return "Patient not found."
        # remove from doctor's list
        if patient.assigned_doctor:
            d = self.find_doctor(patient.assigned_doctor)
            if d and patient_id in d.assigned_patients:
                d.assigned_patients.remove(patient_id)

        # archive
        record = patient.to_dict()
        record["discharge_date"] = datetime.datetime.now().strftime("%Y-%m-%d")
        self.discharged_patients.append(record)

        # remove active
        self.patients = [p for p in self.patients if p.user_id != patient_id]
        self.save_data()
        return f"Patient {patient.name} discharged successfully."

    def view_discharged_patients(self):
        return self.discharged_patients

    def print_all_doctors(self):
        for doctor in self.doctors:
            doctor.display_details()
            print("---")

    def print_all_patients(self):
        for patient in self.patients:
            patient.display_details()
            print("---")

    def group_patients_by_family(self, family_id):
        return [p for p in self.patients if p.family_id == family_id]

    # ---------- reports ----------
    def generate_management_report(self):
        report = {
            "total_doctors": len(self.doctors),
            "total_patients": len(self.patients),
            "patients_per_doctor": {},
            "appointments_per_month": {},
            "patients_by_primary_symptom": {}
        }

        for d in self.doctors:
            report["patients_per_doctor"][d.name] = len(d.assigned_patients)

        # month aggregation
        monthly = {}
        for p in self.patients:
            for a in p.appointments:
                month = (a.get("date") or "")[:7] or "unknown"
                monthly.setdefault(month, 0)
                monthly[month] += 1
        report["appointments_per_month"] = monthly

        for p in self.patients:
            key = (p.symptoms or "Unknown").split()[0]
            report["patients_by_primary_symptom"][key] = report["patients_by_primary_symptom"].get(key, 0) + 1

        return report

    # ---------- admin: user/admin mgmt/search ----------
    def add_admin(self, admin_id, name, address, mobile, password):
        if any(a.user_id == admin_id for a in self.admins):
            return "Admin ID already exists."
        self.admins.append(Admin(admin_id, name, address, mobile, password))
        self.save_data()
        return f"Admin {name} added successfully."

    def delete_admin(self, admin_id):
        for a in list(self.admins):
            if a.user_id == admin_id:
                self.admins.remove(a)
                self.save_data()
                return "Admin deleted successfully."
        return "Admin not found."

    def search_doctor_by_specialization(self, specialization):
        return [d for d in self.doctors if d.specialization.lower() == specialization.lower()]

    def search_patient_by_name(self, name):
        n = name.lower()
        return [p for p in self.patients if n in p.name.lower()]

    # ---------- doctor-side ops ----------
    def update_doctor_profile(self, doctor_id, name=None, address=None, mobile=None, specialization=None):
        return self.update_doctor(doctor_id, name, address, mobile, specialization)

    def add_medical_record(self, patient_id, doctor_id, diagnosis, treatment):
        patient = self.find_patient(patient_id)
        doctor = self.find_doctor(doctor_id)
        if not patient or not doctor:
            return "Patient or doctor not found."
        record = {
            "doctor": doctor_id,
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "diagnosis": diagnosis,
            "treatment": treatment
        }
        patient.medical_records.append(record)
        self.save_data()
        return f"Medical record added for {patient.name}."

    def prescribe_medicine(self, patient_id, doctor_id, medicines):
        patient = self.find_patient(patient_id)
        doctor = self.find_doctor(doctor_id)
        if not patient or not doctor:
            return "Patient or doctor not found."
        prescription = {
            "doctor": doctor_id,
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "medicines": list(medicines)
        }
        patient.prescriptions.append(prescription)
        self.save_data()
        return f"Prescription added for {patient.name}."

    def update_appointment_status(self, doctor_id, patient_id, date, status):
        doctor = self.find_doctor(doctor_id)
        patient = self.find_patient(patient_id)
        if not doctor or not patient:
            return "Patient or doctor not found."
        # doctor view
        updated = False
        for a in doctor.appointments:
            if a["patient"] == patient_id and a["date"] == date:
                a["status"] = status
                updated = True
                break
        # patient view
        for a in patient.appointments:
            if a.get("doctor") == doctor_id and a["date"] == date:
                a["status"] = status
                patient.appointment_status = status
        self.save_data()
        return "Appointment status updated." if updated else "Appointment not found."

    # ---------- patient-side ops ----------
    def register_patient(self, user_id, name, address, mobile, symptoms, age, family_id=None):
        if self.find_patient(user_id):
            return "Patient ID already exists."
        self.patients.append(Patient(user_id, name, address, mobile, symptoms, int(age), family_id))
        self.save_data()
        return f"Patient {name} registered successfully."

    def update_patient_profile(self, patient_id, name=None, address=None, mobile=None, symptoms=None, age=None, family_id=None):
        p = self.find_patient(patient_id)
        if not p:
            return "Patient not found."
        if name: p.name = name
        if address: p.address = address
        if mobile: p.mobile = mobile
        if symptoms is not None: p.symptoms = symptoms
        if age is not None: p.age = int(age)
        if family_id is not None: p.family_id = family_id
        self.save_data()
        return "Patient profile updated."

    def patient_book_appointment(self, patient_id, doctor_id, reason, date):
        p = self.find_patient(patient_id)
        d = self.find_doctor(doctor_id)
        if not p:
            return "Patient not found."

        if doctor_id:
            d = self.find_doctor(doctor_id)
            if not d:
                return "Doctor not found."
        else:
            # pick first available doctor for that date
            d = self.find_available_doctor(date)
            if not d:
                return "No doctors available on this date."
            doctor_id = d.user_id
        msg = p.book_appointment(date=date, reason=reason, doctor_id=doctor_id)
        self.save_data()
        return msg

    def patient_cancel_latest_appointment(self, patient_id):
        p = self.find_patient(patient_id)
        if not p:
            return "Patient not found."
        msg = p.cancel_latest_appointment()
        self.save_data()
        return msg

    def get_patient_medical_records(self, patient_id):
        p = self.find_patient(patient_id)
        return p.medical_records if p else None

    def get_patient_prescriptions(self, patient_id):
        p = self.find_patient(patient_id)
        return p.prescriptions if p else None

    def add_bill_item(self, patient_id, item, amount):
        p = self.find_patient(patient_id)
        if not p:
            return "Patient not found."
        p.bills.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "item": item,
            "amount": float(amount)
        })
        self.save_data()
        return "Bill item added."

    def get_patient_bill(self, patient_id):
        p = self.find_patient(patient_id)
        if not p:
            return None
        total = sum(b.get("amount", 0.0) for b in p.bills)
        return {"items": list(p.bills), "total": float(total)}

    def find_available_doctor(self, date):
        for doctor in self.doctors:
            if not any(a.get("date") == date for a in doctor.appointments):
                return doctor
        return None
