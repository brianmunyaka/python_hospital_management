from User import User


class Doctor(User):
    def __init__(self, user_id, name, address, mobile, specialization,
                 assigned_patients=None, appointments=None):
        super().__init__(user_id, name, address, mobile)
        self.specialization = specialization
        self.assigned_patients = assigned_patients or []  # list[str patient_id]
        # appointments: [{date, patient, reason, status}]
        self.appointments = appointments or []

    def display_details(self):
        print(f"Doctor ID: {self.user_id}")
        print(f"Name: {self.name}")
        print(f"Specialization: {self.specialization}")
        print(f"Address: {self.address}")
        print(f"Mobile: {self.mobile}")
        print(f"Assigned patients: {len(self.assigned_patients)}")

    def view_patient_details(self, patient_id, hospital):
        patient = hospital.find_patient(patient_id)
        if patient:
            patient.display_details()
        else:
            print("Patient not found.")

    def view_appointments(self):
        if not self.appointments:
            print("No appointments scheduled.")
            return
        for a in self.appointments:
            print(f"Date: {a['date']}, Patient: {a['patient']}, Reason: {a['reason']}, Status: {a.get('status','pending')}")

    def to_dict(self):
        d = self.to_dict_base()
        d.update({
            "specialization": self.specialization,
            "assigned_patients": list(self.assigned_patients),
            "appointments": list(self.appointments),
        })
        return d

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            user_id=data["user_id"],
            name=data["name"],
            address=data["address"],
            mobile=data["mobile"],
            specialization=data.get("specialization", ""),
            assigned_patients=data.get("assigned_patients", []),
            appointments=data.get("appointments", []),
        )
