from User import User


class Patient(User):
    def __init__(self, user_id, name, address, mobile, symptoms, age,
                 family_id=None, assigned_doctor=None, appointment_status="pending",
                 admission_status="pending", appointments=None,
                 medical_records=None, prescriptions=None, bills=None):
        super().__init__(user_id, name, address, mobile)
        self.symptoms = symptoms
        self.age = age
        self.family_id = family_id
        # store doctor_id or None
        self.assigned_doctor = assigned_doctor
        self.appointment_status = appointment_status
        self.admission_status = admission_status
        # appointments: [{date, reason, status, doctor}]
        self.appointments = appointments or []
        # medical_records: [{doctor, date, diagnosis, treatment}]
        self.medical_records = medical_records or []
        # prescriptions: [{doctor, date, medicines: [str]}]
        self.prescriptions = prescriptions or []
        # bills: [{date, item, amount}]
        self.bills = bills or []

    def display_details(self):
        print(f"Patient ID: {self.user_id}")
        print(f"Name: {self.name}")
        print(f"Age: {self.age}")
        print(f"Symptoms: {self.symptoms}")
        print(f"Address: {self.address}")
        print(f"Mobile: {self.mobile}")
        print(f"Family ID: {self.family_id}")
        print(f"Assigned Doctor: {self.assigned_doctor}")
        print(f"Appointment Status: {self.appointment_status}")
        print(f"Admission Status: {self.admission_status}")

    # patient self-service helpers
    def apply_admission(self):
        self.admission_status = "pending"
        return f"{self.name} has applied for admission."

    def book_appointment(self, date, reason, doctor_id=None):
        appt = {"date": date, "reason": reason, "status": "pending", "doctor": doctor_id}
        self.appointments.append(appt)
        self.appointment_status = "pending"
        return f"Appointment booked for {date}. Waiting for admin approval."

    def cancel_latest_appointment(self):
        if not self.appointments:
            return "No appointments to cancel."
        self.appointments[-1]["status"] = "cancelled"
        self.appointment_status = "cancelled"
        return "Latest appointment cancelled."

    def add_charge(self, item, amount):
        self.bills.append({"date": None, "item": item, "amount": float(amount)})

    def view_assigned_doctor(self):
        return f"Your assigned doctor is: {self.assigned_doctor}" if self.assigned_doctor else "No doctor assigned yet."

    def check_appointment_status(self):
        return f"Your appointment status is: {self.appointment_status}"

    def to_dict(self):
        d = self.to_dict_base()
        d.update({
            "symptoms": self.symptoms,
            "age": self.age,
            "family_id": self.family_id,
            "assigned_doctor": self.assigned_doctor,
            "appointment_status": self.appointment_status,
            "admission_status": self.admission_status,
            "appointments": list(self.appointments),
            "medical_records": list(self.medical_records),
            "prescriptions": list(self.prescriptions),
            "bills": list(self.bills),
        })
        return d

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            user_id=data["user_id"],
            name=data["name"],
            address=data["address"],
            mobile=data["mobile"],
            symptoms=data.get("symptoms", ""),
            age=data.get("age", 0),
            family_id=data.get("family_id"),
            assigned_doctor=data.get("assigned_doctor"),
            appointment_status=data.get("appointment_status", "pending"),
            admission_status=data.get("admission_status", "pending"),
            appointments=data.get("appointments", []),
            medical_records=data.get("medical_records", []),
            prescriptions=data.get("prescriptions", []),
            bills=data.get("bills", []),
        )
