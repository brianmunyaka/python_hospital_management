import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from functools import partial
from HospitalManagementSystem import HospitalManagementSystem

WIN_W = 1100
WIN_H = 700
ACCENT = "#2b7cff"
BG = "#f4f7fb"
CARD = "#ffffff"
MUTED = "#6b7280"
HEADER_FONT = ("Segoe UI", 16, "bold")
LABEL_FONT = ("Segoe UI", 10)
SMALL_FONT = ("Segoe UI", 9)


class HospitalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Management System — GUI")
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.configure(bg=BG)
        self.hospital = HospitalManagementSystem()

        self._style_setup()
        self._build_main()

    def _style_setup(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("Header.TLabel", background=BG, foreground=ACCENT, font=HEADER_FONT)
        style.configure("TLabel", background=BG, foreground="#222", font=LABEL_FONT)
        style.configure("Accent.TButton", background=ACCENT, foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton",
                  background=[("active", "#1b66d6")])
        style.configure("Danger.TButton", background="#d9534f", foreground="white")
        style.configure("Treeview", background="white", fieldbackground="white", foreground="#222")
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", background=CARD, padding=[12, 8])

    def _build_main(self):
        top = ttk.Frame(self.root, padding=16, style="TFrame")
        top.pack(fill="x", padx=12, pady=12)

        ttk.Label(top, text="Hospital Management System", style="Header.TLabel").pack(side="left")

        btn_frame = ttk.Frame(top, style="TFrame")
        btn_frame.pack(side="right")

        ttk.Button(btn_frame, text="Admin Login", style="Accent.TButton", command=self.admin_login_window).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Patient Portal", style="Accent.TButton", command=self.patient_portal_window).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Doctor Portal", style="Accent.TButton", command=self.doctor_portal_window).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Save & Exit", command=self._exit_app).pack(side="left", padx=6)

        # center card with welcome + quick stats
        card = ttk.Frame(self.root, style="Card.TFrame", padding=18)
        card.place(relx=0.5, rely=0.5, anchor="center", width=WIN_W - 200, height=WIN_H - 200)

        ttk.Label(card, text="Welcome", font=("Segoe UI", 20, "bold"), background=CARD).pack(anchor="w")
        ttk.Label(card, text="Use the buttons on the top-right to enter the Admin, Patient or Doctor portals.",
                  font=SMALL_FONT, background=CARD).pack(anchor="w", pady=(6, 18))

        stats_frame = ttk.Frame(card, style="Card.TFrame")
        stats_frame.pack(fill="both", expand=True)

        self._build_dashboard_stats(stats_frame)

    def _build_dashboard_stats(self, parent):
        d = self.hospital.generate_management_report()
        left = ttk.Frame(parent, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = ttk.Frame(parent, style="Card.TFrame")
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        ttk.Label(left, text=f"Total doctors: {d.get('total_doctors', 0)}", font=("Segoe UI", 12), background=CARD).pack(anchor="w", pady=6)
        ttk.Label(left, text=f"Total patients: {d.get('total_patients', 0)}", font=("Segoe UI", 12), background=CARD).pack(anchor="w", pady=6)

        ttk.Label(left, text="Patients per doctor:", font=("Segoe UI", 11, "underline"), background=CARD).pack(anchor="w", pady=(12, 6))
        for name, cnt in d.get("patients_per_doctor", {}).items():
            ttk.Label(left, text=f" • {name}: {cnt}", background=CARD, font=SMALL_FONT).pack(anchor="w")

        ttk.Label(right, text="Appointments (by month):", font=("Segoe UI", 11, "underline"), background=CARD).pack(anchor="w", pady=(0, 6))
        for month, cnt in d.get("appointments_per_month", {}).items():
            ttk.Label(right, text=f" • {month}: {cnt}", background=CARD, font=SMALL_FONT).pack(anchor="w")

        ttk.Label(right, text="Patients by primary symptom:", font=("Segoe UI", 11, "underline"), background=CARD).pack(anchor="w", pady=(12, 6))
        for k, v in d.get("patients_by_primary_symptom", {}).items():
            ttk.Label(right, text=f" • {k}: {v}", background=CARD, font=SMALL_FONT).pack(anchor="w")

    # ------------------ Admin flow ------------------
    def admin_login_window(self):
        w = tk.Toplevel(self.root)
        w.title("Admin Login")
        w.geometry("400x220")
        w.configure(bg=BG)
        frm = ttk.Frame(w, padding=16, style="Card.TFrame")
        frm.pack(expand=True, fill="both", padx=12, pady=12)

        ttk.Label(frm, text="Admin ID").grid(row=0, column=0, sticky="w", pady=6)
        admin_id = ttk.Entry(frm)
        admin_id.grid(row=0, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="Password").grid(row=1, column=0, sticky="w", pady=6)
        admin_pwd = ttk.Entry(frm, show="*")
        admin_pwd.grid(row=1, column=1, sticky="ew", pady=6)

        def do_login():
            a = self.hospital.admin_login(admin_id.get().strip(), admin_pwd.get().strip())
            if a:
                messagebox.showinfo("OK", f"Welcome {a.name}")
                w.destroy()
                self.admin_dashboard(a)
            else:
                messagebox.showerror("Login failed", "Invalid credentials")

        ttk.Button(frm, text="Login", style="Accent.TButton", command=do_login).grid(row=2, column=1, sticky="e", pady=(12, 0))
        frm.columnconfigure(1, weight=1)

    def admin_dashboard(self, admin):
        win = tk.Toplevel(self.root)
        win.title(f"Admin Dashboard — {admin.name}")
        win.geometry("1000x650")
        win.configure(bg=BG)

        notebook = ttk.Notebook(win)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        # Tabs
        tab_doctors = ttk.Frame(notebook, style="TFrame")
        tab_patients = ttk.Frame(notebook, style="TFrame")
        tab_appointments = ttk.Frame(notebook, style="TFrame")
        tab_discharged = ttk.Frame(notebook, style="TFrame")
        tab_admins = ttk.Frame(notebook, style="TFrame")
        tab_reports = ttk.Frame(notebook, style="TFrame")
        tab_profile = ttk.Frame(notebook, style="TFrame")

        notebook.add(tab_doctors, text="Doctors")
        notebook.add(tab_patients, text="Patients")
        notebook.add(tab_appointments, text="Appointments")
        notebook.add(tab_discharged, text="Discharged")
        notebook.add(tab_admins, text="Admins")
        notebook.add(tab_reports, text="Reports")
        notebook.add(tab_profile, text="My Profile")

        self._build_doctors_tab(tab_doctors)
        self._build_patients_tab(tab_patients)
        self._build_appointments_tab(tab_appointments)
        self._build_discharged_tab(tab_discharged)
        self._build_admins_tab(tab_admins)
        self._build_reports_tab(tab_reports)
        self._build_admin_profile_tab(tab_profile, admin)

    # ---------- Doctors tab ----------
    def _build_doctors_tab(self, parent):
        left = ttk.Frame(parent, width=420, style="Card.TFrame", padding=8)
        left.pack(side="left", fill="y", padx=(12, 6), pady=12)
        right = ttk.Frame(parent, style="Card.TFrame", padding=8)
        right.pack(side="left", fill="both", expand=True, padx=(6, 12), pady=12)

        ttk.Label(left, text="Doctors", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        cols = ("id", "name", "spec", "mobile", "patients")
        tree = ttk.Treeview(left, columns=cols, show="headings", height=20)
        for c, w in (("id", 80), ("name", 160), ("spec", 120), ("mobile", 100), ("patients", 80)):
            tree.heading(c, text=c.title())
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="y", expand=True, pady=(6, 8))

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="Register", style="Accent.TButton", command=partial(self._doctor_register_window, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update", command=partial(self._doctor_update_window, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete", style="Danger.TButton", command=partial(self._doctor_delete_action, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Refresh", command=partial(self._refresh_doctors_tree, tree)).pack(side="left", padx=4)

        # right: details
        ttk.Label(right, text="Doctor Details", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        details = tk.Text(right, height=18, wrap="word", bg=CARD, relief="flat")
        details.pack(fill="both", expand=True, pady=(6, 6))

        def on_select(event):
            sel = tree.selection()
            if not sel:
                return
            did = tree.item(sel[0])["values"][0]
            d = self.hospital.view_doctor(did)
            details.delete("1.0", "end")
            if d:
                lines = [
                    f"ID: {d.user_id}",
                    f"Name: {d.name}",
                    f"Specialization: {d.specialization}",
                    f"Address: {d.address}",
                    f"Mobile: {d.mobile}",
                    f"Assigned patients: {', '.join(d.assigned_patients) if d.assigned_patients else 'None'}",
                    "",
                    "Appointments:",
                ]
                for a in d.appointments:
                    lines.append(f" - {a.get('date')} | Patient: {a.get('patient')} | Reason: {a.get('reason')} | Status: {a.get('status')}")
                details.insert("1.0", "\n".join(lines))
            else:
                details.insert("1.0", "Doctor not found.")

        tree.bind("<<TreeviewSelect>>", on_select)
        self._refresh_doctors_tree(tree)

    def _refresh_doctors_tree(self, tree):
        tree.delete(*tree.get_children())
        for d in self.hospital.doctors:
            tree.insert("", "end", values=(d.user_id, d.name, d.specialization, d.mobile, len(d.assigned_patients)))

    def _doctor_register_window(self, caller_tree):
        w = tk.Toplevel(self.root)
        w.title("Register Doctor")
        w.geometry("420x320")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame")
        frm.pack(fill="both", expand=True)
        labels = ["Doctor ID", "Name", "Address", "Mobile", "Specialization"]
        entries = {}
        for i, lbl in enumerate(labels):
            ttk.Label(frm, text=lbl).grid(row=i, column=0, sticky="w", pady=6)
            e = ttk.Entry(frm)
            e.grid(row=i, column=1, sticky="ew", pady=6)
            entries[lbl] = e
        frm.columnconfigure(1, weight=1)

        def submit():
            msg = self.hospital.register_doctor(
                entries["Doctor ID"].get().strip(),
                entries["Name"].get().strip(),
                entries["Address"].get().strip(),
                entries["Mobile"].get().strip(),
                entries["Specialization"].get().strip()
            )
            messagebox.showinfo("Result", msg)
            w.destroy()
            self._refresh_doctors_tree(caller_tree)

        ttk.Button(frm, text="Submit", style="Accent.TButton", command=submit).grid(row=len(labels), column=1, sticky="e", pady=10)

    def _doctor_update_window(self, caller_tree):
        sel = caller_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a doctor to update.")
            return
        did = caller_tree.item(sel[0])["values"][0]
        doc = self.hospital.view_doctor(did)
        if not doc:
            messagebox.showerror("Error", "Doctor not found.")
            return
        w = tk.Toplevel(self.root); w.title("Update Doctor"); w.geometry("420x300")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        entries = {}
        for i, (lbl, val) in enumerate([("Name", doc.name), ("Address", doc.address), ("Mobile", doc.mobile), ("Specialization", doc.specialization)]):
            ttk.Label(frm, text=lbl).grid(row=i, column=0, sticky="w", pady=6)
            e = ttk.Entry(frm); e.grid(row=i, column=1, sticky="ew", pady=6); e.insert(0, val)
            entries[lbl] = e
        frm.columnconfigure(1, weight=1)

        def do_update():
            msg = self.hospital.update_doctor(did,
                                              name=entries["Name"].get().strip() or None,
                                              address=entries["Address"].get().strip() or None,
                                              mobile=entries["Mobile"].get().strip() or None,
                                              specialization=entries["Specialization"].get().strip() or None)
            messagebox.showinfo("Result", msg)
            w.destroy()
            self._refresh_doctors_tree(caller_tree)

        ttk.Button(frm, text="Update", style="Accent.TButton", command=do_update).grid(row=4, column=1, sticky="e", pady=8)

    def _doctor_delete_action(self, caller_tree):
        sel = caller_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a doctor to delete.")
            return
        did = caller_tree.item(sel[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Delete doctor {did}?"):
            return
        msg = self.hospital.delete_doctor(did)
        messagebox.showinfo("Result", msg)
        self._refresh_doctors_tree(caller_tree)

    # ---------- Patients tab ----------
    def _build_patients_tab(self, parent):
        left = ttk.Frame(parent, width=420, style="Card.TFrame", padding=8)
        left.pack(side="left", fill="y", padx=(12, 6), pady=12)
        right = ttk.Frame(parent, style="Card.TFrame", padding=8)
        right.pack(side="left", fill="both", expand=True, padx=(6, 12), pady=12)

        ttk.Label(left, text="Patients", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        cols = ("id", "name", "age", "doctor", "appt_status")
        tree = ttk.Treeview(left, columns=cols, show="headings", height=20)
        for c, w in (("id", 100), ("name", 160), ("age", 60), ("doctor", 120), ("appt_status", 100)):
            tree.heading(c, text=c.title())
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="y", expand=True, pady=(6, 8))

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="Register", style="Accent.TButton", command=partial(self._patient_register_window, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update", command=partial(self._patient_update_window, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="View Details", command=partial(self._patient_view_details, tree)).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Refresh", command=partial(self._refresh_patients_tree, tree)).pack(side="left", padx=4)

        # right panel: actions
        ttk.Label(right, text="Quick Actions", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        act_frame = ttk.Frame(right, style="Card.TFrame", padding=6)
        act_frame.pack(fill="x", pady=(6, 6))
        ttk.Button(act_frame, text="Assign Doctor to Patient", command=self._assign_doctor_window).pack(side="left", padx=6)
        ttk.Button(act_frame, text="Relocate Patient", command=self._relocate_patient_window).pack(side="left", padx=6)
        ttk.Button(act_frame, text="Discharge Patient", command=self._discharge_patient_window).pack(side="left", padx=6)

        # search
        search_frame = ttk.Frame(right, style="Card.TFrame")
        search_frame.pack(fill="x", pady=(10, 6))
        ttk.Label(search_frame, text="Search patient by name").grid(row=0, column=0, sticky="w")
        s_entry = ttk.Entry(search_frame); s_entry.grid(row=0, column=1, sticky="ew", padx=6)
        s_btn = ttk.Button(search_frame, text="Search", command=lambda: self._search_patients(s_entry.get(), tree))
        s_btn.grid(row=0, column=2, padx=6)
        search_frame.columnconfigure(1, weight=1)

        self._refresh_patients_tree(tree)

    def _refresh_patients_tree(self, tree):
        tree.delete(*tree.get_children())
        for p in self.hospital.patients:
            tree.insert("", "end", values=(p.user_id, p.name, p.age, p.assigned_doctor or "None", p.appointment_status))

    def _patient_register_window(self, caller_tree):
        w = tk.Toplevel(self.root); w.title("Register Patient"); w.geometry("440x420")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        labels = ["Patient ID", "Name", "Address", "Mobile", "Symptoms", "Age", "Family ID (optional)"]
        entries = {}
        for i, lbl in enumerate(labels):
            ttk.Label(frm, text=lbl).grid(row=i, column=0, sticky="w", pady=6)
            e = ttk.Entry(frm); e.grid(row=i, column=1, sticky="ew", pady=6); entries[lbl] = e
        frm.columnconfigure(1, weight=1)

        def submit():
            msg = self.hospital.register_patient(
                entries["Patient ID"].get().strip(),
                entries["Name"].get().strip(),
                entries["Address"].get().strip(),
                entries["Mobile"].get().strip(),
                entries["Symptoms"].get().strip(),
                entries["Age"].get().strip(),
                entries["Family ID (optional)"].get().strip() or None
            )
            messagebox.showinfo("Result", msg)
            w.destroy()
            self._refresh_patients_tree(caller_tree)

        ttk.Button(frm, text="Submit", style="Accent.TButton", command=submit).grid(row=len(labels), column=1, sticky="e", pady=8)

    def _patient_update_window(self, caller_tree):
        sel = caller_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a patient to update.")
            return
        pid = caller_tree.item(sel[0])["values"][0]
        p = self.hospital.view_patient(pid)
        if not p:
            messagebox.showerror("Error", "Patient not found.")
            return
        w = tk.Toplevel(self.root); w.title("Update Patient"); w.geometry("420x360")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        entries = {}
        for i, (lbl, val) in enumerate([("Name", p.name), ("Address", p.address), ("Mobile", p.mobile), ("Symptoms", p.symptoms), ("Age", p.age), ("Family ID", p.family_id or "")]):
            ttk.Label(frm, text=lbl).grid(row=i, column=0, sticky="w", pady=6)
            e = ttk.Entry(frm); e.grid(row=i, column=1, sticky="ew", pady=6); e.insert(0, val)
            entries[lbl] = e
        frm.columnconfigure(1, weight=1)

        def do_update():
            msg = self.hospital.update_patient_profile(
                pid,
                name=entries["Name"].get().strip() or None,
                address=entries["Address"].get().strip() or None,
                mobile=entries["Mobile"].get().strip() or None,
                symptoms=entries["Symptoms"].get().strip() or None,
                age=entries["Age"].get().strip() or None,
                family_id=entries["Family ID"].get().strip() or None
            )
            messagebox.showinfo("Result", msg)
            w.destroy()
            self._refresh_patients_tree(caller_tree)

        ttk.Button(frm, text="Update", style="Accent.TButton", command=do_update).grid(row=6, column=1, sticky="e", pady=8)

    def _patient_view_details(self, caller_tree):
        sel = caller_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a patient to view.")
            return
        pid = caller_tree.item(sel[0])["values"][0]
        p = self.hospital.view_patient(pid)
        if not p:
            messagebox.showerror("Error", "Patient not found.")
            return
        w = tk.Toplevel(self.root); w.title(f"Patient: {p.name}"); w.geometry("520x420")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        txt = tk.Text(frm, wrap="word", bg=CARD, relief="flat")
        txt.pack(fill="both", expand=True)
        out = [
            f"ID: {p.user_id}",
            f"Name: {p.name}",
            f"Age: {p.age}",
            f"Symptoms: {p.symptoms}",
            f"Address: {p.address}",
            f"Mobile: {p.mobile}",
            f"Family ID: {p.family_id}",
            f"Assigned Doctor: {p.assigned_doctor}",
            f"Appointment Status: {p.appointment_status}",
            f"Admission Status: {p.admission_status}",
            "",
            "Appointments:",
        ]
        for a in p.appointments:
            out.append(f" - {a.get('date')} | Reason: {a.get('reason')} | Status: {a.get('status')} | Doctor: {a.get('doctor')}")
        out.append("")
        out.append("Medical records:")
        for r in p.medical_records:
            out.append(f" - {r.get('date')} | Dr:{r.get('doctor')} | Dx:{r.get('diagnosis')}")
        out.append("")
        out.append("Prescriptions:")
        for pr in p.prescriptions:
            out.append(f" - {pr.get('date')} | Dr:{pr.get('doctor')} | Meds:{', '.join(pr.get('medicines', []))}")
        out.append("")
        out.append("Bills:")
        for b in p.bills:
            out.append(f" - {b.get('date')} | {b.get('item')} | {b.get('amount')}")
        txt.insert("1.0", "\n".join(out))

    def _search_patients(self, name, tree):
        res = self.hospital.search_patient_by_name(name.strip())
        tree.delete(*tree.get_children())
        for p in res:
            tree.insert("", "end", values=(p.user_id, p.name, p.age, p.assigned_doctor or "None", p.appointment_status))

    def _assign_doctor_window(self):
        w = tk.Toplevel(self.root); w.title("Assign Doctor"); w.geometry("420x220")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Patient ID").grid(row=0, column=0, sticky="w", pady=6)
        pid_e = ttk.Entry(frm); pid_e.grid(row=0, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="Doctor ID").grid(row=1, column=0, sticky="w", pady=6)
        did_e = ttk.Entry(frm); did_e.grid(row=1, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)

        def do_assign():
            msg = self.hospital.assign_doctor(pid_e.get().strip(), did_e.get().strip())
            messagebox.showinfo("Result", msg)
            w.destroy()

        ttk.Button(frm, text="Assign", style="Accent.TButton", command=do_assign).grid(row=2, column=1, sticky="e", pady=10)

    def _relocate_patient_window(self):
        w = tk.Toplevel(self.root); w.title("Relocate Patient"); w.geometry("420x220")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Patient ID").grid(row=0, column=0, sticky="w", pady=6)
        pid_e = ttk.Entry(frm); pid_e.grid(row=0, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="New Doctor ID").grid(row=1, column=0, sticky="w", pady=6)
        did_e = ttk.Entry(frm); did_e.grid(row=1, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)

        def do_relocate():
            msg = self.hospital.relocate_patient(pid_e.get().strip(), did_e.get().strip())
            messagebox.showinfo("Result", msg)
            w.destroy()

        ttk.Button(frm, text="Relocate", style="Accent.TButton", command=do_relocate).grid(row=2, column=1, sticky="e", pady=10)

    def _discharge_patient_window(self):
        pid = tk.simpledialog.askstring("Discharge", "Enter patient ID to discharge:")
        if not pid:
            return
        msg = self.hospital.discharge_patient(pid.strip())
        messagebox.showinfo("Result", msg)

    # ---------- Appointments tab ----------
    def _build_appointments_tab(self, parent):
        ttk.Label(parent, text="Pending Appointments", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(12, 6))
        cols = ("patient", "date", "reason", "requested_doctor")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=20)
        for c, w in (("patient", 120), ("date", 140), ("reason", 340), ("requested_doctor", 160)):
            tree.heading(c, text=c.title())
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=(0, 6))

        btns = ttk.Frame(parent); btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Refresh", command=partial(self._refresh_pending_appointments, tree)).pack(side="left", padx=6)
        ttk.Button(btns, text="Approve Selected", style="Accent.TButton", command=partial(self._approve_selected_appointment, tree)).pack(side="left", padx=6)
        ttk.Button(btns, text="Reject Selected", style="Danger.TButton", command=partial(self._reject_selected_appointment, tree)).pack(side="left", padx=6)
        self._refresh_pending_appointments(tree)

    def _refresh_pending_appointments(self, tree):
        tree.delete(*tree.get_children())
        for p in self.hospital.patients:
            for a in p.appointments:
                if a.get("status") == "pending":
                    tree.insert("", "end", values=(p.user_id, a.get("date"), a.get("reason"), a.get("doctor") or "Any"))

    def _approve_selected_appointment(self, tree):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an appointment to approve.")
            return
        items = [tree.item(s)["values"] for s in sel]
        # pick first selected
        patient_id, date, reason, requested = items[0]
        # ask which doctor to assign
        did = tk.simpledialog.askstring("Approve", "Enter doctor ID to assign (or leave blank to use requested):")
        if not did:
            # if requested has doctor id, use it; else ask again
            did = requested if requested != "Any" else tk.simpledialog.askstring("Approve", "Enter doctor ID to assign:")
            if not did:
                messagebox.showerror("Error", "No doctor provided.")
                return
        msg = self.hospital.approve_appointment(patient_id, did.strip())
        messagebox.showinfo("Result", msg)
        self._refresh_pending_appointments(tree)

    def _reject_selected_appointment(self, tree):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an appointment to reject.")
            return
        patient_id = tree.item(sel[0])["values"][0]
        reason = tk.simpledialog.askstring("Reject reason", "Reason for rejection (optional):") or "Not specified"
        msg = self.hospital.reject_appointment(patient_id, reason)
        messagebox.showinfo("Result", msg)
        self._refresh_pending_appointments(tree)

    # ---------- Discharged tab ----------
    def _build_discharged_tab(self, parent):
        ttk.Label(parent, text="Discharged Patients", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=12)
        cols = ("id", "name", "discharge_date", "assigned_doctor")
        tree = ttk.Treeview(parent, columns=cols, show="headings")
        for c, w in (("id", 120), ("name", 200), ("discharge_date", 140), ("assigned_doctor", 160)):
            tree.heading(c, text=c.title())
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        btns = ttk.Frame(parent); btns.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(btns, text="Refresh", command=partial(self._refresh_discharged_tree, tree)).pack(side="left", padx=6)
        self._refresh_discharged_tree(tree)

    def _refresh_discharged_tree(self, tree):
        tree.delete(*tree.get_children())
        for r in self.hospital.view_discharged_patients():
            tree.insert("", "end", values=(r.get("user_id"), r.get("name"), r.get("discharge_date"), r.get("assigned_doctor")))

    # ---------- Admins tab ----------
    def _build_admins_tab(self, parent):
        ttk.Label(parent, text="Admin Accounts", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(12, 6))
        frame = ttk.Frame(parent); frame.pack(fill="both", expand=True, padx=12, pady=12)
        cols = ("id", "name", "mobile", "address")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c, w in (("id", 120), ("name", 200), ("mobile", 140), ("address", 300)):
            tree.heading(c, text=c.title())
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, side="left")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview); sb.pack(side="left", fill="y")
        tree.configure(yscrollcommand=sb.set)

        btns = ttk.Frame(parent); btns.pack(fill="x", padx=12)
        ttk.Button(btns, text="Add Admin", style="Accent.TButton", command=lambda: self._add_admin_window(tree)).pack(side="left", padx=6)
        ttk.Button(btns, text="Delete Admin", command=lambda: self._delete_admin(tree)).pack(side="left", padx=6)
        ttk.Button(btns, text="Refresh", command=partial(self._refresh_admins_tree, tree)).pack(side="left", padx=6)
        self._refresh_admins_tree(tree)

    def _add_admin_window(self, caller_tree):
        w = tk.Toplevel(self.root); w.title("Add Admin"); w.geometry("420x300")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        labels = ["Admin ID", "Name", "Address", "Mobile", "Password"]
        entries = {}
        for i, lbl in enumerate(labels):
            ttk.Label(frm, text=lbl).grid(row=i, column=0, sticky="w", pady=6)
            e = ttk.Entry(frm); e.grid(row=i, column=1, sticky="ew", pady=6); entries[lbl] = e
        frm.columnconfigure(1, weight=1)

        def submit():
            msg = self.hospital.add_admin(entries["Admin ID"].get().strip(),
                                          entries["Name"].get().strip(),
                                          entries["Address"].get().strip(),
                                          entries["Mobile"].get().strip(),
                                          entries["Password"].get().strip())
            messagebox.showinfo("Result", msg)
            w.destroy()
            self._refresh_admins_tree(caller_tree)
        ttk.Button(frm, text="Add", style="Accent.TButton", command=submit).grid(row=len(labels), column=1, sticky="e", pady=8)

    def _delete_admin(self, caller_tree):
        # pick admin via simpledialog
        aid = tk.simpledialog.askstring("Delete Admin", "Enter admin ID to delete:")
        if not aid:
            return
        if not messagebox.askyesno("Confirm", f"Delete admin {aid}?"):
            return
        msg = self.hospital.delete_admin(aid.strip())
        messagebox.showinfo("Result", msg)
        self._refresh_admins_tree(caller_tree)

    def _refresh_admins_tree(self, tree):
        tree.delete(*tree.get_children())
        for a in self.hospital.admins:
            tree.insert("", "end", values=(a.user_id, a.name, a.mobile, a.address))

    # ---------- Reports tab ----------
    def _build_reports_tab(self, parent):
        ttk.Label(parent, text="Management Report", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(12, 6))
        txt = tk.Text(parent, bg=CARD, relief="flat")
        txt.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_report():
            r = self.hospital.generate_management_report()
            txt.delete("1.0", "end")
            lines = []
            lines.append(f"Total doctors: {r.get('total_doctors')}")
            lines.append(f"Total patients: {r.get('total_patients')}")
            lines.append("\nPatients per doctor:")
            for k, v in r.get("patients_per_doctor", {}).items(): lines.append(f" - {k}: {v}")
            lines.append("\nAppointments per month:")
            for k, v in r.get("appointments_per_month", {}).items(): lines.append(f" - {k}: {v}")
            lines.append("\nPatients by primary symptom:")
            for k, v in r.get("patients_by_primary_symptom", {}).items(): lines.append(f" - {k}: {v}")
            txt.insert("1.0", "\n".join(lines))
        ttk.Button(parent, text="Refresh Report", style="Accent.TButton", command=refresh_report).pack(padx=12, pady=(0, 12), anchor="ne")
        refresh_report()

    def _build_admin_profile_tab(self, parent, admin):
        frm = ttk.Frame(parent, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Profile", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(frm, text="ID:").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Label(frm, text=admin.user_id).grid(row=1, column=1, sticky="w", pady=6)
        ttk.Label(frm, text="Name:").grid(row=2, column=0, sticky="w", pady=6)
        name_e = ttk.Entry(frm); name_e.grid(row=2, column=1, sticky="ew", pady=6); name_e.insert(0, admin.name)
        ttk.Label(frm, text="Address:").grid(row=3, column=0, sticky="w", pady=6)
        addr_e = ttk.Entry(frm); addr_e.grid(row=3, column=1, sticky="ew", pady=6); addr_e.insert(0, admin.address)
        ttk.Label(frm, text="Mobile:").grid(row=4, column=0, sticky="w", pady=6)
        mob_e = ttk.Entry(frm); mob_e.grid(row=4, column=1, sticky="ew", pady=6); mob_e.insert(0, admin.mobile)
        frm.columnconfigure(1, weight=1)

        def do_update():
            admin.update_info(name=name_e.get().strip() or None, address=addr_e.get().strip() or None, mobile=mob_e.get().strip() or None)
            self.hospital.save_data()
            messagebox.showinfo("Done", "Profile updated.")
        ttk.Button(frm, text="Update Profile", style="Accent.TButton", command=do_update).grid(row=5, column=1, sticky="e", pady=10)

    # ------------------ Doctor portal ------------------
    def doctor_portal_window(self):
        w = tk.Toplevel(self.root); w.title("Doctor Portal"); w.geometry("420x220")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Enter Doctor ID", font=("Segoe UI", 12)).grid(row=0, column=0, sticky="w", pady=6)
        did_e = ttk.Entry(frm); did_e.grid(row=0, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)

        def open_doc():
            did = did_e.get().strip()
            if not did:
                messagebox.showwarning("Required", "Enter doctor ID")
                return
            d = self.hospital.view_doctor(did)
            if not d:
                messagebox.showerror("Not found", "Doctor not found")
                return
            w.destroy()
            self.doctor_dashboard(d)
        ttk.Button(frm, text="Open", style="Accent.TButton", command=open_doc).grid(row=1, column=1, sticky="e", pady=10)

    def doctor_dashboard(self, doctor):
        win = tk.Toplevel(self.root); win.title(f"Doctor Dashboard — {doctor.name}"); win.geometry("1000x650")
        nb = ttk.Notebook(win); nb.pack(fill="both", expand=True, padx=12, pady=12)
        tab_profile = ttk.Frame(nb); tab_patients = ttk.Frame(nb); tab_appointments = ttk.Frame(nb); tab_med = ttk.Frame(nb)
        nb.add(tab_profile, text="Profile"); nb.add(tab_patients, text="Assigned Patients"); nb.add(tab_appointments, text="Appointments"); nb.add(tab_med, text="Records/Prescriptions")

        # Profile
        frm = ttk.Frame(tab_profile, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text=f"Dr. {doctor.name}", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        info = tk.Text(frm, height=10, bg=CARD, relief="flat")
        info.pack(fill="x", pady=8)
        info.insert("1.0", f"ID: {doctor.user_id}\nName: {doctor.name}\nSpecialization: {doctor.specialization}\nMobile: {doctor.mobile}\nAddress: {doctor.address}\nAssigned patients: {len(doctor.assigned_patients)}")

        # Patients
        cols = ("id", "name", "age", "status")
        tree = ttk.Treeview(tab_patients, columns=cols, show="headings")
        for c, w in (("id", 140), ("name", 240), ("age", 80), ("status", 140)):
            tree.heading(c, text=c.title()); tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_patients():
            tree.delete(*tree.get_children())
            for pid in doctor.assigned_patients:
                p = self.hospital.view_patient(pid)
                if p:
                    tree.insert("", "end", values=(p.user_id, p.name, p.age, p.appointment_status))
        refresh_patients()
        ttk.Button(tab_patients, text="Refresh", command=refresh_patients).pack(anchor="e", padx=12)

        # Appointments
        cols2 = ("date", "patient", "reason", "status")
        tree2 = ttk.Treeview(tab_appointments, columns=cols2, show="headings")
        for c, w in (("date", 140), ("patient", 140), ("reason", 320), ("status", 120)):
            tree2.heading(c, text=c.title()); tree2.column(c, width=w, anchor="center")
        tree2.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_appointments():
            tree2.delete(*tree2.get_children())
            for a in doctor.appointments:
                tree2.insert("", "end", values=(a.get("date"), a.get("patient"), a.get("reason"), a.get("status")))
        refresh_appointments()
        def update_selected_status():
            sel = tree2.selection()
            if not sel:
                messagebox.showwarning("Select", "Select appointment to update.")
                return
            row = tree2.item(sel[0])["values"]
            date, patient_id = row[0], row[1]
            status = tk.simpledialog.askstring("Status", "Enter new status (completed/missed):")
            if not status:
                return
            msg = self.hospital.update_appointment_status(doctor.user_id, patient_id, date, status)
            messagebox.showinfo("Result", msg)
            refresh_appointments()
        ttk.Button(tab_appointments, text="Refresh", command=refresh_appointments).pack(side="right", padx=12, pady=(0,12))
        ttk.Button(tab_appointments, text="Update Status", command=update_selected_status).pack(side="right", padx=6, pady=(0,12))

        # Records / prescriptions
        frm_med = ttk.Frame(tab_med, padding=12, style="Card.TFrame"); frm_med.pack(fill="both", expand=True)
        ttk.Label(frm_med, text="Patient ID").grid(row=0, column=0, sticky="w")
        pid_e = ttk.Entry(frm_med); pid_e.grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm_med, text="Diagnosis").grid(row=1, column=0, sticky="w")
        diag_e = ttk.Entry(frm_med); diag_e.grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm_med, text="Treatment").grid(row=2, column=0, sticky="w")
        tr_e = ttk.Entry(frm_med); tr_e.grid(row=2, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm_med, text="Medicines (comma separated)").grid(row=3, column=0, sticky="w")
        meds_e = ttk.Entry(frm_med); meds_e.grid(row=3, column=1, sticky="ew", padx=6, pady=6)
        frm_med.columnconfigure(1, weight=1)
        def add_record():
            pid = pid_e.get().strip(); diag = diag_e.get().strip(); tr = tr_e.get().strip()
            if not pid or not diag:
                messagebox.showwarning("Required", "Patient ID and Diagnosis required.")
                return
            msg = self.hospital.add_medical_record(pid, doctor.user_id, diag, tr)
            messagebox.showinfo("Result", msg)
        def prescribe():
            pid = pid_e.get().strip(); meds = [m.strip() for m in meds_e.get().split(",") if m.strip()]
            if not pid or not meds:
                messagebox.showwarning("Required", "Patient ID and medicines required.")
                return
            msg = self.hospital.prescribe_medicine(pid, doctor.user_id, meds)
            messagebox.showinfo("Result", msg)
        ttk.Button(frm_med, text="Add Medical Record", style="Accent.TButton", command=add_record).grid(row=4, column=1, sticky="e", pady=8)
        ttk.Button(frm_med, text="Prescribe Medicine", command=prescribe).grid(row=4, column=0, sticky="w", pady=8)

    # ------------------ Patient portal ------------------
    def patient_portal_window(self):
        w = tk.Toplevel(self.root); w.title("Patient Portal"); w.geometry("520x300")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Are you a new patient or existing?", font=("Segoe UI", 12)).grid(row=0, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Button(frm, text="Register (New)", style="Accent.TButton", command=partial(self._patient_register_window, None)).grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        ttk.Button(frm, text="Open My Account (Existing)", command=self._patient_login_window).grid(row=1, column=1, sticky="ew", padx=6, pady=8)

    def _patient_login_window(self):
        w = tk.Toplevel(self.root); w.title("Patient Login"); w.geometry("420x180")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Patient ID").grid(row=0, column=0, sticky="w", pady=6)
        pid_e = ttk.Entry(frm); pid_e.grid(row=0, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)
        def open_patient():
            pid = pid_e.get().strip()
            if not pid:
                messagebox.showwarning("Required", "Enter patient ID")
                return
            p = self.hospital.view_patient(pid)
            if not p:
                messagebox.showerror("Not found", "Patient not found")
                return
            w.destroy()
            self.patient_dashboard(p)
        ttk.Button(frm, text="Open", style="Accent.TButton", command=open_patient).grid(row=1, column=1, sticky="e", pady=8)

    def patient_dashboard(self, patient):
        win = tk.Toplevel(self.root); win.title(f"Patient Portal — {patient.name}"); win.geometry("980x640")
        nb = ttk.Notebook(win); nb.pack(fill="both", expand=True, padx=12, pady=12)
        tab_profile = ttk.Frame(nb); tab_appointments = ttk.Frame(nb); tab_records = ttk.Frame(nb); tab_pres = ttk.Frame(nb); tab_bill = ttk.Frame(nb)
        nb.add(tab_profile, text="Profile"); nb.add(tab_appointments, text="Appointments"); nb.add(tab_records, text="Medical Records"); nb.add(tab_pres, text="Prescriptions"); nb.add(tab_bill, text="Bill")

        # Profile
        frm = ttk.Frame(tab_profile, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text=f"{patient.name}", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(frm, text="ID:").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Label(frm, text=patient.user_id).grid(row=1, column=1, sticky="w")
        ttk.Label(frm, text="Name:").grid(row=2, column=0, sticky="w", pady=6)
        name_e = ttk.Entry(frm); name_e.grid(row=2, column=1, sticky="ew", pady=6); name_e.insert(0, patient.name)
        ttk.Label(frm, text="Address:").grid(row=3, column=0, sticky="w", pady=6)
        addr_e = ttk.Entry(frm); addr_e.grid(row=3, column=1, sticky="ew", pady=6); addr_e.insert(0, patient.address)
        ttk.Label(frm, text="Mobile:").grid(row=4, column=0, sticky="w", pady=6)
        mob_e = ttk.Entry(frm); mob_e.grid(row=4, column=1, sticky="ew", pady=6); mob_e.insert(0, patient.mobile)
        ttk.Label(frm, text="Symptoms:").grid(row=5, column=0, sticky="w", pady=6)
        sym_e = ttk.Entry(frm); sym_e.grid(row=5, column=1, sticky="ew", pady=6); sym_e.insert(0, patient.symptoms)
        ttk.Label(frm, text="Age:").grid(row=6, column=0, sticky="w", pady=6)
        age_e = ttk.Entry(frm); age_e.grid(row=6, column=1, sticky="ew", pady=6); age_e.insert(0, patient.age)
        ttk.Button(frm, text="Update Profile", style="Accent.TButton", command=lambda: self._patient_profile_update(patient, name_e.get(), addr_e.get(), mob_e.get(), sym_e.get(), age_e.get())).grid(row=7, column=1, sticky="e", pady=12)
        frm.columnconfigure(1, weight=1)

        # Appointments
        ap_tree = ttk.Treeview(tab_appointments, columns=("date", "reason", "doctor", "status"), show="headings")
        for c, w in (("date", 150), ("reason", 360), ("doctor", 160), ("status", 120)):
            ap_tree.heading(c, text=c.title()); ap_tree.column(c, width=w, anchor="center")
        ap_tree.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_appts():
            ap_tree.delete(*ap_tree.get_children())
            for a in patient.appointments:
                ap_tree.insert("", "end", values=(a.get("date"), a.get("reason"), a.get("doctor") or "Any", a.get("status")))
        refresh_appts()
        btnf = ttk.Frame(tab_appointments)
        btnf.pack(fill="x", padx=12, pady=6)

        ttk.Button(btnf, text="Book Appointment",
                   command=lambda: self._patient_book_window(patient, refresh_appts)
                   ).pack(side="left", padx=(0, 6))

        ttk.Button(btnf, text="Cancel Latest",
                   command=lambda: self._patient_cancel_latest(patient, refresh_appts)
                   ).pack(side="left", padx=(0, 6))
        ttk.Button(btnf, text="Refresh", command=refresh_appts).pack(side="right", padx=6)

        # Records
        rec_txt = tk.Text(tab_records, bg=CARD, relief="flat")
        rec_txt.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_records():
            rec_txt.delete("1.0", "end")
            recs = self.hospital.get_patient_medical_records(patient.user_id)
            rec_txt.insert("1.0", str(recs if recs is not None else "No records"))
        refresh_records()
        ttk.Button(tab_records, text="Refresh", command=refresh_records).pack(anchor="e", padx=12, pady=(0,12))

        # Prescriptions
        pres_txt = tk.Text(tab_pres, bg=CARD, relief="flat")
        pres_txt.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_pres():
            pres_txt.delete("1.0", "end")
            pres = self.hospital.get_patient_prescriptions(patient.user_id)
            pres_txt.insert("1.0", str(pres if pres is not None else "No prescriptions"))
        refresh_pres()
        ttk.Button(tab_pres, text="Refresh", command=refresh_pres).pack(anchor="e", padx=12, pady=(0,12))

        # Bills
        bill_txt = tk.Text(tab_bill, bg=CARD, relief="flat")
        bill_txt.pack(fill="both", expand=True, padx=12, pady=12)
        def refresh_bill():
            bill = self.hospital.get_patient_bill(patient.user_id)
            bill_txt.delete("1.0", "end")
            if bill is None:
                bill_txt.insert("1.0", "Patient not found")
            else:
                lines = [f"{it['date']}: {it['item']} — {it['amount']}" for it in bill["items"]]
                lines.append(f"\nTotal: {bill['total']}")
                bill_txt.insert("1.0", "\n".join(lines))
        refresh_bill()
        ttk.Button(tab_bill, text="Refresh", command=refresh_bill).pack(anchor="e", padx=12, pady=(0,12))

        # Admission quick action
        # adm_btn = ttk.Button(win, text="Apply for Admission", style="Accent.TButton", command=lambda: self._patient_apply_admission(patient))
        # adm_btn.place(relx=0.02, rely=0.92)

    def _patient_profile_update(self, patient, name, addr, mobile, symptoms, age):
        msg = self.hospital.update_patient_profile(patient.user_id, name=name, address=addr, mobile=mobile, symptoms=symptoms, age=age)
        messagebox.showinfo("Result", msg)
        patient = self.hospital.view_patient(patient.user_id)

    def _patient_book_window(self, patient, refresh_cb):
        w = tk.Toplevel(self.root); w.title("Book Appointment"); w.geometry("420x260")
        frm = ttk.Frame(w, padding=12, style="Card.TFrame"); frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Doctor ID (or leave blank)").grid(row=0, column=0, sticky="w", pady=6)
        did_e = ttk.Entry(frm); did_e.grid(row=0, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="Date (YYYY-MM-DD)").grid(row=1, column=0, sticky="w", pady=6)
        date_e = ttk.Entry(frm); date_e.grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Label(frm, text="Reason").grid(row=2, column=0, sticky="w", pady=6)
        reason_e = ttk.Entry(frm); reason_e.grid(row=2, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)
        def do_book():
            msg = self.hospital.patient_book_appointment(patient.user_id, did_e.get().strip() or None, reason_e.get().strip(), date_e.get().strip())
            messagebox.showinfo("Result", msg)
            w.destroy(); refresh_cb()
        ttk.Button(frm, text="Book", style="Accent.TButton", command=do_book).grid(row=3, column=1, sticky="e", pady=10)

    def _patient_cancel_latest(self, patient, refresh_cb):
        msg = self.hospital.patient_cancel_latest_appointment(patient.user_id)
        messagebox.showinfo("Result", msg)
        refresh_cb()

    def _patient_apply_admission(self, patient):
        msg = patient.apply_admission()
        self.hospital.save_data()
        messagebox.showinfo("Result", msg)

    # ------------------ Utilities ------------------
    def _exit_app(self):
        self.hospital.save_data()
        self.root.quit()


if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalGUI(root)
    root.mainloop()
