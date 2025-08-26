import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
from datetime import datetime, timedelta


class LicenseManager:
    def __init__(self):
        # default trial license (7 days)
        self.license_type = "Trial"
        self.expiry_date = datetime.now() + timedelta(days=7)
        self.active = True

        # admin credentials
        self.admin_user = "admin"
        self.admin_pass = "admin123"

    # ---------- STATUS ----------
    def status(self):
        if not self.active:
            return {"type": "Inactive", "days_remaining": 0, "expires_on": "Expired"}

        days_left = (self.expiry_date - datetime.now()).days
        return {
            "type": self.license_type,
            "days_remaining": max(0, days_left),
            "expires_on": self.expiry_date.strftime("%Y-%m-%d"),
        }

    # ---------- ACTIVATE ----------
    def activate(self, key: str):
        """Check if key exists in licenses.json"""
        if not os.path.exists(self.file):
            return False

        with open(self.file, "r") as f:
            valid_keys = json.load(f)

        if key not in valid_keys:
            return False

        info = valid_keys[key]
        self.license_type = info["type"]
        self.expiry_date = datetime.now() + timedelta(days=info["days"]) if info["days"] else datetime.now() + timedelta(days=365*100)
        self.active = True
        self.save_license()
        return True


    # ---------- ADMIN LOGIN ----------
    def admin_login(self, username, password):
        return username == self.admin_user and password == self.admin_pass

    def add_generated_key(self, key, ltype, days=None):
        if os.path.exists(self.file):
            with open(self.file, "r") as f:
                data = json.load(f)
        else:
            data = {}

        data[key] = {"type": ltype, "days": days}
        with open(self.file, "w") as f:
            json.dump(data, f, indent=2)


class LicenseManagerUI:
    def __init__(self, parent, license: LicenseManager):
        self.license = license
        self.win = tk.Toplevel(parent)
        self.win.title("License Manager")
        self.win.geometry("500x400")

        # Notebook (tabs)
        nb = ttk.Notebook(self.win)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ---------------- Status Tab ----------------
        status_tab = ttk.Frame(nb)
        nb.add(status_tab, text="Status")

        self.lbl_status = ttk.Label(status_tab, text="", font=("Arial", 11))
        self.lbl_status.pack(pady=20)
        self.refresh_status()

        # ---------------- Activate Tab ----------------
        act_tab = ttk.Frame(nb)
        nb.add(act_tab, text="Activate")

        ttk.Label(act_tab, text="Enter License Key:").pack(anchor="w", padx=20, pady=(20, 5))
        self.key_var = tk.StringVar()
        ttk.Entry(act_tab, textvariable=self.key_var).pack(fill=tk.X, padx=20, pady=5)
        ttk.Button(act_tab, text="Activate", command=self.do_activate).pack(pady=10)

        # ---------------- Admin Tab ----------------
        admin_tab = ttk.Frame(nb)
        nb.add(admin_tab, text="Admin")

        ttk.Label(admin_tab, text="Username:").pack(anchor="w", padx=20, pady=(20, 5))
        self.admin_user = tk.StringVar()
        ttk.Entry(admin_tab, textvariable=self.admin_user).pack(fill=tk.X, padx=20, pady=5)

        ttk.Label(admin_tab, text="Password:").pack(anchor="w", padx=20, pady=(10, 5))
        self.admin_pass = tk.StringVar()
        ttk.Entry(admin_tab, textvariable=self.admin_pass, show="*").pack(fill=tk.X, padx=20, pady=5)

        ttk.Button(admin_tab, text="Login", command=self.do_admin_login).pack(pady=15)

    # ---------------- Status Helpers ----------------
    def refresh_status(self):
        st = self.license.status()
        txt = (
            f"License Type: {st['type']}\n"
            f"Days Remaining: {st['days_remaining']}\n"
            f"Expires: {st['expires_on']}"
        )
        self.lbl_status.config(text=txt)

    # ---------------- Activate ----------------
    def do_activate(self):
        if self.license.activate(self.key_var.get()):
            messagebox.showinfo("Activate", "License activated successfully.")
        else:
            messagebox.showerror("Activate", "Invalid license key.")
        self.refresh_status()

    # ---------------- Admin ----------------
    def do_admin_login(self):
        if self.license.admin_login(self.admin_user.get(), self.admin_pass.get()):
            messagebox.showinfo("Admin", "Login successful")
            self.open_key_generator()
        else:
            messagebox.showerror("Admin", "Invalid credentials")

    # ---------------- Key Generator ----------------
    def open_key_generator(self):
        win = tk.Toplevel(self.win)
        win.title("Admin Panel - License Management")
        win.geometry("500x350")

        ttk.Label(win, text="License Generation Panel", font=("Arial", 12, "bold")).pack(pady=10)

        frame = ttk.LabelFrame(win, text="Generate License", padding=10)
        frame.pack(fill="x", padx=10, pady=10)

        # License type
        ttk.Label(frame, text="License Type:").grid(row=0, column=0, sticky="w")
        ltype_var = tk.StringVar(value="Trial")
        ltype_combo = ttk.Combobox(frame, textvariable=ltype_var,
                                   values=["Trial", "Pro", "Lifetime"], state="readonly")
        ltype_combo.grid(row=0, column=1, pady=5)

        # Duration
        ttk.Label(frame, text="Duration (days):").grid(row=1, column=0, sticky="w")
        duration_var = tk.StringVar(value="365")
        ttk.Entry(frame, textvariable=duration_var).grid(row=1, column=1, pady=5)

        # Generated key
        ttk.Label(frame, text="Generated Key:").grid(row=2, column=0, sticky="w")
        key_var = tk.StringVar()
        ttk.Entry(frame, textvariable=key_var, width=30).grid(row=2, column=1, pady=5)

        # Functions
        def generate_key():
            ltype = ltype_var.get().upper()
            dur = duration_var.get()
            rand_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if ltype == "LIFETIME":
                key = f"LIFETIME-XXXX-{rand_part}"
            else:
                key = f"{ltype}-{dur}-{rand_part}"
            key_var.set(key)

        def copy_key():
            if key_var.get():
                win.clipboard_clear()
                win.clipboard_append(key_var.get())
                messagebox.showinfo("Copied", "Key copied to clipboard!")

        ttk.Button(frame, text="Generate Key", command=generate_key).grid(row=3, column=0, pady=10)
        ttk.Button(frame, text="Copy Key", command=copy_key).grid(row=3, column=1, pady=10)


    def add_generated_key(self, key, ltype, days=None):
        if os.path.exists(self.file):
            with open(self.file, "r") as f:
                data = json.load(f)
        else:
            data = {}

        data[key] = {"type": ltype, "days": days}
        with open(self.file, "w") as f:
            json.dump(data, f, indent=2)

    # ---------------- NEW METHODS ----------------
    def get_all_keys(self):
        """Return all stored keys with details"""
        if os.path.exists(self.file):
            with open(self.file, "r") as f:
                return json.load(f)
        return {}

    def remove_key(self, key):
        """Remove a license key"""
        if not os.path.exists(self.file):
            return False

        with open(self.file, "r") as f:
            data = json.load(f)

        if key in data:
            del data[key]
            with open(self.file, "w") as f:
                json.dump(data, f, indent=2)
            return True
        return False


        # Info section
        info = ttk.LabelFrame(win, text="License Information", padding=10)
        info.pack(fill="x", padx=10, pady=10)

        ttk.Label(
            info,
            text="License Key Formats:\n"
                 "TRIAL-<days>-XXXXXXXX\n"
                 "PRO-<days>-XXXXXXXX\n"
                 "LIFETIME-XXXX-XXXXXXXX",
            justify="left"
        ).pack(anchor="w")
