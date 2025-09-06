import sys
import unittest
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from HospitalManagementSystem import HospitalManagementSystem
from Admin import Admin

class TestHospitalManagementSystem(unittest.TestCase):

    def setUp(self):
        # clean test data
        for f in ["patients.json", "doctors.json", "admins.json", "discharged_patients.json"]:
            if os.path.exists(f):
                os.remove(f)
        self.hms = HospitalManagementSystem()
        self.hms.patients = []
        self.hms.doctors = []
        self.hms.admins = [Admin("admin1", "Admin User", "HQ", "999999", "admin123")]
        self.hms.discharged_patients = []
        self.hms.register_doctor("D1", "Dr. Smith", "Address", "111111", "Cardiology")
        self.hms.register_patient("P1", "John Doe", "Address", "222222", "Cough", 30)

    def test_admin_login_success_and_failure(self):
        # success
        admin = self.hms.admin_login("admin1", "admin123")
        self.assertIsNotNone(admin)
        self.assertEqual(admin.user_id, "admin1")

        # failure
        admin = self.hms.admin_login("wrong", "wrong")
        self.assertIsNone(admin)

    def test_register_doctor_success(self):
        result = self.hms.register_doctor("D2", "Dr. Alice", "Addr", "333333", "Dermatology")
        self.assertIn("registered successfully", result)

    def test_register_doctor_duplicate(self):
        result = self.hms.register_doctor("D1", "Duplicate", "Addr", "444444", "ENT")
        self.assertEqual(result, "Doctor ID already exists.")

    def test_update_doctor(self):
        result = self.hms.update_doctor("D1", name="Dr. Updated")
        self.assertEqual(result, "Doctor information updated successfully.")
        self.assertEqual(self.hms.find_doctor("D1").name, "Dr. Updated")

    def test_delete_doctor(self):
        result = self.hms.delete_doctor("D1")
        self.assertEqual(result, "Doctor deleted successfully.")
        self.assertIsNone(self.hms.find_doctor("D1"))

    def test_register_patient_duplicate(self):
        result = self.hms.register_patient("P1", "Jane", "Addr", "555555", "Fever", 25)
        self.assertEqual(result, "Patient ID already exists.")

    def test_update_patient_profile(self):
        result = self.hms.update_patient_profile("P1", name="John Updated", age=31)
        self.assertEqual(result, "Patient profile updated.")
        self.assertEqual(self.hms.find_patient("P1").name, "John Updated")

    def test_patient_book_and_approve_appointment(self):
        self.hms.patient_book_appointment("P1", "D1", "Checkup", "2025-09-05")
        result = self.hms.approve_appointment("P1", "D1")
        self.assertIn("approved", result.lower())
        self.assertEqual(self.hms.find_patient("P1").appointment_status, "approved")

    def test_appointment_rejection(self):
        self.hms.register_doctor("D1", "Dr. Smith", "Nairobi", "12345", "Cardiology")
        self.hms.register_patient("P1", "John Doe", "Kisumu", "98765", "Fever", 30)

        self.hms.patient_book_appointment("P1", "D1", "Checkup", "2025-09-10")
        reject_msg = self.hms.reject_appointment("P1", reason="Doctor unavailable")
        self.assertIn("rejected", reject_msg)

    def test_add_bill_item_and_total(self):
        self.hms.add_bill_item("P1", "X-Ray", 100)
        self.hms.add_bill_item("P1", "Blood Test", 50)
        bill = self.hms.get_patient_bill("P1")
        self.assertEqual(bill["total"], 150.0)
        self.assertEqual(len(bill["items"]), 2)

    def test_generate_management_report_counts(self):
        report = self.hms.generate_management_report()
        self.assertEqual(report["total_doctors"], 1)
        self.assertEqual(report["total_patients"], 1)
        self.assertIn("Dr. Smith", report["patients_per_doctor"])

    def test_discharge_patient(self):
        result = self.hms.discharge_patient("P1")
        self.assertIn("discharged successfully", result.lower())
        self.assertIsNone(self.hms.find_patient("P1"))
        self.assertTrue(any(rec["user_id"] == "P1" for rec in self.hms.discharged_patients))

    def test_add_medical_record(self):
        self.hms.assign_doctor("P1", "D1")
        result = self.hms.add_medical_record("P1", "D1", "Flu", "Rest")
        self.assertIn("added", result.lower())
        self.assertTrue(any(rec["diagnosis"] == "Flu" for rec in self.hms.find_patient("P1").medical_records))

    def test_prescribe_medicine(self):
        self.hms.assign_doctor("P1", "D1")
        result = self.hms.prescribe_medicine("P1", "D1", ["Paracetamol", "Vitamin C"])
        self.assertIn("prescription added", result.lower())
        self.assertTrue(any("Paracetamol" in rec["medicines"] for rec in self.hms.find_patient("P1").prescriptions))

if __name__ == "__main__":

    unittest.main()
