import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
from datetime import datetime

# Database Setup Class
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('garbage_collection.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_default_admin()

    def create_tables(self):
        # Admin table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        # Zones table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS zones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zone_name TEXT UNIQUE NOT NULL,
                collection_day TEXT NOT NULL
            )
        ''')
        
        # Workers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS workers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                zone_id INTEGER,
                truck_id INTEGER,
                FOREIGN KEY (zone_id) REFERENCES zones(id),
                FOREIGN KEY (truck_id) REFERENCES trucks(id)
            )
        ''')
        
        # Trucks table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS trucks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                truck_number TEXT UNIQUE NOT NULL,
                zone_id INTEGER,
                status TEXT DEFAULT 'Available',
                FOREIGN KEY (zone_id) REFERENCES zones(id)
            )
        ''')
        
        # Complaints table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                citizen_name TEXT NOT NULL,
                address TEXT NOT NULL,
                zone_id INTEGER,
                complaint_type TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Pending',
                date_submitted TEXT,
                date_resolved TEXT,
                FOREIGN KEY (zone_id) REFERENCES zones(id)
            )
        ''')
        
        self.conn.commit()
    
    def insert_default_admin(self):
        try:
            self.cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", 
                              ('admin', 'admin123'))
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass
    
    def close(self):
        self.conn.close()

# Zone Class
class Zone:
    def __init__(self, zone_name, collection_day):
        self.zone_name = zone_name
        self.collection_day = collection_day
    
    def save_to_db(self, db):
        try:
            db.cursor.execute("INSERT INTO zones (zone_name, collection_day) VALUES (?, ?)",
                            (self.zone_name, self.collection_day))
            db.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

# Worker Class
class Worker:
    def __init__(self, name, zone_id, truck_id):
        self.name = name
        self.zone_id = zone_id
        self.truck_id = truck_id
    
    def save_to_db(self, db):
        db.cursor.execute("INSERT INTO workers (name, zone_id, truck_id) VALUES (?, ?, ?)",
                        (self.name, self.zone_id, self.truck_id))
        db.conn.commit()
        return True

# Truck Class
class Truck:
    def __init__(self, truck_number, zone_id, status='Available'):
        self.truck_number = truck_number
        self.zone_id = zone_id
        self.status = status
    
    def save_to_db(self, db):
        try:
            db.cursor.execute("INSERT INTO trucks (truck_number, zone_id, status) VALUES (?, ?, ?)",
                            (self.truck_number, self.zone_id, self.status))
            db.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

# Complaint Class
class Complaint:
    def __init__(self, citizen_name, address, zone_id, complaint_type, description):
        self.citizen_name = citizen_name
        self.address = address
        self.zone_id = zone_id
        self.complaint_type = complaint_type
        self.description = description
        self.date_submitted = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def save_to_db(self, db):
        db.cursor.execute('''INSERT INTO complaints 
                           (citizen_name, address, zone_id, complaint_type, description, date_submitted)
                           VALUES (?, ?, ?, ?, ?, ?)''',
                        (self.citizen_name, self.address, self.zone_id, 
                         self.complaint_type, self.description, self.date_submitted))
        db.conn.commit()
        return db.cursor.lastrowid

# Main Application Class
class GarbageCollectionSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("City Garbage Collection System")
        self.root.geometry("800x600")
        self.db = Database()
        self.show_main_menu()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_main_menu(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#2c3e50")
        frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(frame, text="City Garbage Collection System", 
                        font=("Arial", 24, "bold"), bg="#2c3e50", fg="white")
        title.pack(pady=50)
        
        btn_admin = tk.Button(frame, text="Admin Login", font=("Arial", 14),
                             width=20, height=2, command=self.show_admin_login)
        btn_admin.pack(pady=10)
        
        btn_citizen = tk.Button(frame, text="Citizen Portal", font=("Arial", 14),
                               width=20, height=2, command=self.show_citizen_menu)
        btn_citizen.pack(pady=10)
        
        btn_exit = tk.Button(frame, text="Exit", font=("Arial", 14),
                            width=20, height=2, command=self.root.quit)
        btn_exit.pack(pady=10)
    
    def show_admin_login(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#34495e")
        frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(frame, text="Admin Login", font=("Arial", 20, "bold"),
                        bg="#34495e", fg="white")
        title.pack(pady=30)
        
        tk.Label(frame, text="Username:", font=("Arial", 12), bg="#34495e", fg="white").pack(pady=5)
        username_entry = tk.Entry(frame, font=("Arial", 12), width=30)
        username_entry.pack(pady=5)
        
        tk.Label(frame, text="Password:", font=("Arial", 12), bg="#34495e", fg="white").pack(pady=5)
        password_entry = tk.Entry(frame, font=("Arial", 12), width=30, show="*")
        password_entry.pack(pady=5)
        
        def login():
            username = username_entry.get()
            password = password_entry.get()
            
            self.db.cursor.execute("SELECT * FROM admins WHERE username=? AND password=?",
                                  (username, password))
            result = self.db.cursor.fetchone()
            
            if result:
                messagebox.showinfo("Success", "Login Successful!")
                self.show_admin_dashboard()
            else:
                messagebox.showerror("Error", "Invalid credentials!")
        
        btn_login = tk.Button(frame, text="Login", font=("Arial", 12),
                             width=15, command=login)
        btn_login.pack(pady=20)
        
        btn_back = tk.Button(frame, text="Back", font=("Arial", 12),
                            width=15, command=self.show_main_menu)
        btn_back.pack(pady=5)
    
    def show_admin_dashboard(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#16a085")
        frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(frame, text="Admin Dashboard", font=("Arial", 22, "bold"),
                        bg="#16a085", fg="white")
        title.pack(pady=30)
        
        btn_zones = tk.Button(frame, text="Manage Zones", font=("Arial", 12),
                             width=25, height=2, command=self.manage_zones)
        btn_zones.pack(pady=8)
        
        btn_workers = tk.Button(frame, text="Manage Workers", font=("Arial", 12),
                               width=25, height=2, command=self.manage_workers)
        btn_workers.pack(pady=8)
        
        btn_trucks = tk.Button(frame, text="Manage Trucks", font=("Arial", 12),
                              width=25, height=2, command=self.manage_trucks)
        btn_trucks.pack(pady=8)
        
        btn_complaints = tk.Button(frame, text="Handle Complaints", font=("Arial", 12),
                                  width=25, height=2, command=self.handle_complaints)
        btn_complaints.pack(pady=8)
        
        btn_reports = tk.Button(frame, text="View Reports", font=("Arial", 12),
                               width=25, height=2, command=self.view_reports)
        btn_reports.pack(pady=8)
        
        btn_logout = tk.Button(frame, text="Logout", font=("Arial", 12),
                              width=25, height=2, command=self.show_main_menu)
        btn_logout.pack(pady=8)
    
    def manage_zones(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Zone Management", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Add Zone Section
        add_frame = tk.LabelFrame(frame, text="Add New Zone", font=("Arial", 12))
        add_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(add_frame, text="Zone Name:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        zone_name_entry = tk.Entry(add_frame, font=("Arial", 10), width=25)
        zone_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Collection Day:", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=5)
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_combo = ttk.Combobox(add_frame, values=days, font=("Arial", 10), width=23)
        day_combo.grid(row=1, column=1, padx=5, pady=5)
        
        def add_zone():
            zone_name = zone_name_entry.get()
            collection_day = day_combo.get()
            
            if zone_name and collection_day:
                zone = Zone(zone_name, collection_day)
                if zone.save_to_db(self.db):
                    messagebox.showinfo("Success", "Zone added successfully!")
                    zone_name_entry.delete(0, tk.END)
                    day_combo.set('')
                    refresh_zones()
                else:
                    messagebox.showerror("Error", "Zone already exists!")
            else:
                messagebox.showwarning("Warning", "Please fill all fields!")
        
        btn_add = tk.Button(add_frame, text="Add Zone", font=("Arial", 10),
                           command=add_zone)
        btn_add.grid(row=2, column=0, columnspan=2, pady=10)
        
        # View Zones Section
        view_frame = tk.LabelFrame(frame, text="Existing Zones", font=("Arial", 12))
        view_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tree = ttk.Treeview(view_frame, columns=("ID", "Zone Name", "Collection Day"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Zone Name", text="Zone Name")
        tree.heading("Collection Day", text="Collection Day")
        tree.column("ID", width=50)
        tree.column("Zone Name", width=200)
        tree.column("Collection Day", width=150)
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def refresh_zones():
            for item in tree.get_children():
                tree.delete(item)
            
            self.db.cursor.execute("SELECT * FROM zones")
            zones = self.db.cursor.fetchall()
            for zone in zones:
                tree.insert('', tk.END, values=zone)
        
        refresh_zones()
        
        btn_back = tk.Button(frame, text="Back to Dashboard", font=("Arial", 12),   
                            command=self.show_admin_dashboard)
        btn_back.pack(pady=10)
    
    def manage_workers(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Worker Management", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Add Worker Section
        add_frame = tk.LabelFrame(frame, text="Add New Worker", font=("Arial", 12))
        add_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(add_frame, text="Worker Name:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        worker_name_entry = tk.Entry(add_frame, font=("Arial", 10), width=25)
        worker_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Assign Zone:", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=5)
        
        # Get zones for dropdown
        self.db.cursor.execute("SELECT id, zone_name FROM zones")
        zones = self.db.cursor.fetchall()
        zone_dict = {f"{z[1]}": z[0] for z in zones}
        
        zone_combo = ttk.Combobox(add_frame, values=list(zone_dict.keys()), font=("Arial", 10), width=23)
        zone_combo.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Assign Truck:", font=("Arial", 10)).grid(row=2, column=0, padx=5, pady=5)
        
        # Get trucks for dropdown
        self.db.cursor.execute("SELECT id, truck_number FROM trucks")
        trucks = self.db.cursor.fetchall()
        truck_dict = {f"{t[1]}": t[0] for t in trucks}
        
        truck_combo = ttk.Combobox(add_frame, values=list(truck_dict.keys()), font=("Arial", 10), width=23)
        truck_combo.grid(row=2, column=1, padx=5, pady=5)
        
        def add_worker():
            worker_name = worker_name_entry.get()
            zone_name = zone_combo.get()
            truck_number = truck_combo.get()
            
            if worker_name and zone_name and truck_number:
                zone_id = zone_dict.get(zone_name)
                truck_id = truck_dict.get(truck_number)
                
                worker = Worker(worker_name, zone_id, truck_id)
                if worker.save_to_db(self.db):
                    messagebox.showinfo("Success", "Worker added successfully!")
                    worker_name_entry.delete(0, tk.END)
                    zone_combo.set('')
                    truck_combo.set('')
                    refresh_workers()
            else:
                messagebox.showwarning("Warning", "Please fill all fields!")
        
        btn_add = tk.Button(add_frame, text="Add Worker", font=("Arial", 10),
                           command=add_worker)
        btn_add.grid(row=3, column=0, columnspan=2, pady=10)
        
        # View Workers Section
        view_frame = tk.LabelFrame(frame, text="Existing Workers", font=("Arial", 12))
        view_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tree = ttk.Treeview(view_frame, columns=("ID", "Name", "Zone", "Truck"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Zone", text="Zone")
        tree.heading("Truck", text="Truck")
        tree.column("ID", width=50)
        tree.column("Name", width=150)
        tree.column("Zone", width=150)
        tree.column("Truck", width=100)
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def refresh_workers():
            for item in tree.get_children():
                tree.delete(item)
            
            self.db.cursor.execute('''
                SELECT w.id, w.name, z.zone_name, t.truck_number 
                FROM workers w
                LEFT JOIN zones z ON w.zone_id = z.id
                LEFT JOIN trucks t ON w.truck_id = t.id
            ''')
            workers = self.db.cursor.fetchall()
            for worker in workers:
                tree.insert('', tk.END, values=worker)
        
        refresh_workers()
        
        btn_back = tk.Button(frame, text="Back to Dashboard", font=("Arial", 12),
                            command=self.show_admin_dashboard)
        btn_back.pack(pady=10)
    
    def manage_trucks(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Truck Management", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Add Truck Section
        add_frame = tk.LabelFrame(frame, text="Add New Truck", font=("Arial", 12))
        add_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(add_frame, text="Truck Number:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        truck_number_entry = tk.Entry(add_frame, font=("Arial", 10), width=25)
        truck_number_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Assign Zone:", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=5)
        
        # Get zones for dropdown
        self.db.cursor.execute("SELECT id, zone_name FROM zones")
        zones = self.db.cursor.fetchall()
        zone_dict = {f"{z[1]}": z[0] for z in zones}
        
        zone_combo = ttk.Combobox(add_frame, values=list(zone_dict.keys()), font=("Arial", 10), width=23)
        zone_combo.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Status:", font=("Arial", 10)).grid(row=2, column=0, padx=5, pady=5)
        status_combo = ttk.Combobox(add_frame, values=['Available', 'In Use', 'Maintenance'], 
                                   font=("Arial", 10), width=23)
        status_combo.grid(row=2, column=1, padx=5, pady=5)
        status_combo.set('Available')
        
        def add_truck():
            truck_number = truck_number_entry.get()
            zone_name = zone_combo.get()
            status = status_combo.get()
            
            if truck_number and zone_name and status:
                zone_id = zone_dict.get(zone_name)
                
                truck = Truck(truck_number, zone_id, status)
                if truck.save_to_db(self.db):
                    messagebox.showinfo("Success", "Truck added successfully!")
                    truck_number_entry.delete(0, tk.END)
                    zone_combo.set('')
                    status_combo.set('Available')
                    refresh_trucks()
                else:
                    messagebox.showerror("Error", "Truck number already exists!")
            else:
                messagebox.showwarning("Warning", "Please fill all fields!")
        
        btn_add = tk.Button(add_frame, text="Add Truck", font=("Arial", 10),
                           command=add_truck)
        btn_add.grid(row=3, column=0, columnspan=2, pady=10)
        
        # View Trucks Section
        view_frame = tk.LabelFrame(frame, text="Existing Trucks", font=("Arial", 12))
        view_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tree = ttk.Treeview(view_frame, columns=("ID", "Truck Number", "Zone", "Status"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Truck Number", text="Truck Number")
        tree.heading("Zone", text="Zone")
        tree.heading("Status", text="Status")
        tree.column("ID", width=50)
        tree.column("Truck Number", width=150)
        tree.column("Zone", width=150)
        tree.column("Status", width=100)
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def refresh_trucks():
            for item in tree.get_children():
                tree.delete(item)
            
            self.db.cursor.execute('''
                SELECT t.id, t.truck_number, z.zone_name, t.status 
                FROM trucks t
                LEFT JOIN zones z ON t.zone_id = z.id
            ''')
            trucks = self.db.cursor.fetchall()
            for truck in trucks:
                tree.insert('', tk.END, values=truck)
        
        refresh_trucks()
        
        btn_back = tk.Button(frame, text="Back to Dashboard", font=("Arial", 12),
                            command=self.show_admin_dashboard)
        btn_back.pack(pady=10)
    
    def handle_complaints(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Complaint Management", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # View Complaints Section
        view_frame = tk.LabelFrame(frame, text="All Complaints", font=("Arial", 12))
        view_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tree = ttk.Treeview(view_frame, columns=("ID", "Citizen", "Address", "Type", "Status", "Date"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Citizen", text="Citizen")
        tree.heading("Address", text="Address")
        tree.heading("Type", text="Type")
        tree.heading("Status", text="Status")
        tree.heading("Date", text="Date")
        tree.column("ID", width=40)
        tree.column("Citizen", width=120)
        tree.column("Address", width=150)
        tree.column("Type", width=100)
        tree.column("Status", width=80)
        tree.column("Date", width=130)
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def refresh_complaints():
            for item in tree.get_children():
                tree.delete(item)
            
            self.db.cursor.execute('''
                SELECT id, citizen_name, address, complaint_type, status, date_submitted
                FROM complaints
                ORDER BY date_submitted DESC
            ''')
            complaints = self.db.cursor.fetchall()
            for complaint in complaints:
                tree.insert('', tk.END, values=complaint)
        
        refresh_complaints()
        
        # Update Complaint Section
        update_frame = tk.LabelFrame(frame, text="Update Complaint Status", font=("Arial", 12))
        update_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(update_frame, text="Complaint ID:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        complaint_id_entry = tk.Entry(update_frame, font=("Arial", 10), width=15)
        complaint_id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(update_frame, text="New Status:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5)
        status_combo = ttk.Combobox(update_frame, values=['Pending', 'In Progress', 'Resolved'], 
                                   font=("Arial", 10), width=15)
        status_combo.grid(row=0, column=3, padx=5, pady=5)
        
        def update_status():
            complaint_id = complaint_id_entry.get()
            new_status = status_combo.get()
            
            if complaint_id and new_status:
                date_resolved = None
                if new_status == 'Resolved':
                    date_resolved = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                self.db.cursor.execute('''
                    UPDATE complaints 
                    SET status = ?, date_resolved = ?
                    WHERE id = ?
                ''', (new_status, date_resolved, complaint_id))
                self.db.conn.commit()
                
                if self.db.cursor.rowcount > 0:
                    messagebox.showinfo("Success", f"Complaint #{complaint_id} updated to {new_status}!")
                    complaint_id_entry.delete(0, tk.END)
                    status_combo.set('')
                    refresh_complaints()
                else:
                    messagebox.showerror("Error", "Complaint ID not found!")
            else:
                messagebox.showwarning("Warning", "Please fill all fields!")
        
        btn_update = tk.Button(update_frame, text="Update Status", font=("Arial", 10),
                              command=update_status)
        btn_update.grid(row=0, column=4, padx=5, pady=5)
        
        btn_back = tk.Button(frame, text="Back to Dashboard", font=("Arial", 12),
                            command=self.show_admin_dashboard)
        btn_back.pack(pady=10)
    
    def view_reports(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="System Reports", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Report Display Area
        report_text = scrolledtext.ScrolledText(frame, font=("Courier", 10), height=20, width=80)
        report_text.pack(fill=tk.BOTH, expand=True, pady=10)
        
        def generate_report():
            report_text.delete(1.0, tk.END)
            
            report = "=" * 80 + "\n"
            report += "CITY GARBAGE COLLECTION SYSTEM - COMPREHENSIVE REPORT\n"
            report += "=" * 80 + "\n\n"
            
            # Zone Statistics
            report += "1. ZONES SUMMARY\n"
            report += "-" * 80 + "\n"
            self.db.cursor.execute("SELECT COUNT(*) FROM zones")
            zone_count = self.db.cursor.fetchone()[0]
            report += f"Total Zones: {zone_count}\n\n"
            
            self.db.cursor.execute("SELECT zone_name, collection_day FROM zones")
            zones = self.db.cursor.fetchall()
            for zone in zones:
                report += f"  - {zone[0]}: Collection Day - {zone[1]}\n"
            report += "\n"
            
            # Worker Statistics
            report += "2. WORKERS SUMMARY\n"
            report += "-" * 80 + "\n"
            self.db.cursor.execute("SELECT COUNT(*) FROM workers")
            worker_count = self.db.cursor.fetchone()[0]
            report += f"Total Workers: {worker_count}\n\n"
            
            # Truck Statistics
            report += "3. TRUCKS SUMMARY\n"
            report += "-" * 80 + "\n"
            self.db.cursor.execute("SELECT COUNT(*) FROM trucks")
            truck_count = self.db.cursor.fetchone()[0]
            report += f"Total Trucks: {truck_count}\n\n"
            
            self.db.cursor.execute("SELECT status, COUNT(*) FROM trucks GROUP BY status")
            truck_status = self.db.cursor.fetchall()
            for status in truck_status:
                report += f"  - {status[0]}: {status[1]} truck(s)\n"
            report += "\n"
            
            # Complaint Statistics
            report += "4. COMPLAINTS SUMMARY\n"
            report += "-" * 80 + "\n"
            self.db.cursor.execute("SELECT COUNT(*) FROM complaints")
            complaint_count = self.db.cursor.fetchone()[0]
            report += f"Total Complaints: {complaint_count}\n\n"
            
            self.db.cursor.execute("SELECT status, COUNT(*) FROM complaints GROUP BY status")
            complaint_status = self.db.cursor.fetchall()
            for status in complaint_status:
                report += f"  - {status[0]}: {status[1]} complaint(s)\n"
            report += "\n"
            
            self.db.cursor.execute("SELECT complaint_type, COUNT(*) FROM complaints GROUP BY complaint_type")
            complaint_types = self.db.cursor.fetchall()
            if complaint_types:
                report += "Complaints by Type:\n"
                for ctype in complaint_types:
                    report += f"  - {ctype[0]}: {ctype[1]} complaint(s)\n"
            report += "\n"
            
            # Recent Complaints
            report += "5. RECENT COMPLAINTS (Last 5)\n"
            report += "-" * 80 + "\n"
            self.db.cursor.execute('''
                SELECT id, citizen_name, complaint_type, status, date_submitted
                FROM complaints
                ORDER BY date_submitted DESC
                LIMIT 5
            ''')
            recent = self.db.cursor.fetchall()
            if recent:
                for comp in recent:
                    report += f"ID: {comp[0]} | Citizen: {comp[1]} | Type: {comp[2]}\n"
                    report += f"Status: {comp[3]} | Date: {comp[4]}\n\n"
            else:
                report += "No complaints recorded yet.\n"
            
            report += "=" * 80 + "\n"
            report += f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            report += "=" * 80 + "\n"
            
            report_text.insert(1.0, report)
        
        btn_generate = tk.Button(frame, text="Generate Report", font=("Arial", 12),
                                command=generate_report)
        btn_generate.pack(pady=5)
        
        btn_back = tk.Button(frame, text="Back to Dashboard", font=("Arial", 12),
                            command=self.show_admin_dashboard)
        btn_back.pack(pady=5)
    
    def show_citizen_menu(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg="#27ae60")
        frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(frame, text="Citizen Portal", font=("Arial", 22, "bold"),
                        bg="#27ae60", fg="white")
        title.pack(pady=40)
        
        btn_complaint = tk.Button(frame, text="Submit Complaint", font=("Arial", 12),
                                 width=25, height=2, command=self.submit_complaint)
        btn_complaint.pack(pady=10)
        
        btn_schedule = tk.Button(frame, text="Check Collection Schedule", font=("Arial", 12),
                                width=25, height=2, command=self.check_schedule)
        btn_schedule.pack(pady=10)
        
        btn_status = tk.Button(frame, text="Check Complaint Status", font=("Arial", 12),
                              width=25, height=2, command=self.check_complaint_status)
        btn_status.pack(pady=10)
        
        btn_back = tk.Button(frame, text="Back to Main Menu", font=("Arial", 12),
                            width=25, height=2, command=self.show_main_menu)
        btn_back.pack(pady=10)
    
    def submit_complaint(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Submit Complaint", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        form_frame = tk.Frame(frame)
        form_frame.pack(pady=10)
        
        tk.Label(form_frame, text="Your Name:", font=("Arial", 11)).grid(row=0, column=0, sticky='w', padx=5, pady=8)
        name_entry = tk.Entry(form_frame, font=("Arial", 11), width=35)
        name_entry.grid(row=0, column=1, padx=5, pady=8)
        
        tk.Label(form_frame, text="Address:", font=("Arial", 11)).grid(row=1, column=0, sticky='w', padx=5, pady=8)
        address_entry = tk.Entry(form_frame, font=("Arial", 11), width=35)
        address_entry.grid(row=1, column=1, padx=5, pady=8)
        
        tk.Label(form_frame, text="Zone:", font=("Arial", 11)).grid(row=2, column=0, sticky='w', padx=5, pady=8)
        
        # Get zones for dropdown
        self.db.cursor.execute("SELECT id, zone_name FROM zones")
        zones = self.db.cursor.fetchall()
        zone_dict = {f"{z[1]}": z[0] for z in zones}
        
        zone_combo = ttk.Combobox(form_frame, values=list(zone_dict.keys()), font=("Arial", 11), width=33)
        zone_combo.grid(row=2, column=1, padx=5, pady=8)
        
        tk.Label(form_frame, text="Complaint Type:", font=("Arial", 11)).grid(row=3, column=0, sticky='w', padx=5, pady=8)
        complaint_types = ['Missed Pickup', 'Uncollected Garbage', 'Overflowing Bin', 
                          'Damaged Bin', 'Special Pickup Request', 'Other']
        type_combo = ttk.Combobox(form_frame, values=complaint_types, font=("Arial", 11), width=33)
        type_combo.grid(row=3, column=1, padx=5, pady=8)
        
        tk.Label(form_frame, text="Description:", font=("Arial", 11)).grid(row=4, column=0, sticky='nw', padx=5, pady=8)
        desc_text = tk.Text(form_frame, font=("Arial", 11), width=35, height=5)
        desc_text.grid(row=4, column=1, padx=5, pady=8)
        
        def submit():
            name = name_entry.get()
            address = address_entry.get()
            zone_name = zone_combo.get()
            complaint_type = type_combo.get()
            description = desc_text.get(1.0, tk.END).strip()
            
            if name and address and zone_name and complaint_type:
                zone_id = zone_dict.get(zone_name)
                
                complaint = Complaint(name, address, zone_id, complaint_type, description)
                complaint_id = complaint.save_to_db(self.db)
                
                messagebox.showinfo("Success", 
                    f"Complaint submitted successfully!\n\nYour Complaint ID: {complaint_id}\n\n"
                    "Please save this ID to check your complaint status later.")
                
                name_entry.delete(0, tk.END)
                address_entry.delete(0, tk.END)
                zone_combo.set('')
                type_combo.set('')
                desc_text.delete(1.0, tk.END)
            else:
                messagebox.showwarning("Warning", "Please fill all required fields!")
        
        btn_submit = tk.Button(frame, text="Submit Complaint", font=("Arial", 12),
                              width=20, command=submit)
        btn_submit.pack(pady=15)
        
        btn_back = tk.Button(frame, text="Back to Citizen Portal", font=("Arial", 12),
                            width=20, command=self.show_citizen_menu)
        btn_back.pack(pady=5)
    
    def check_schedule(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Collection Schedule", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Schedule Display
        schedule_frame = tk.LabelFrame(frame, text="Zones and Collection Days", font=("Arial", 12))
        schedule_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tree = ttk.Treeview(schedule_frame, columns=("Zone", "Collection Day"), show="headings", height=15)
        tree.heading("Zone", text="Zone Name")
        tree.heading("Collection Day", text="Collection Day")
        tree.column("Zone", width=300)
        tree.column("Collection Day", width=250)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.db.cursor.execute("SELECT zone_name, collection_day FROM zones ORDER BY zone_name")
        zones = self.db.cursor.fetchall()
        
        if zones:
            for zone in zones:
                tree.insert('', tk.END, values=zone)
        else:
            info_label = tk.Label(schedule_frame, text="No zones configured yet.", 
                                 font=("Arial", 12), fg="red")
            info_label.pack(pady=20)
        
        btn_back = tk.Button(frame, text="Back to Citizen Portal", font=("Arial", 12),
                            width=25, command=self.show_citizen_menu)
        btn_back.pack(pady=10)
    
    def check_complaint_status(self):
        self.clear_window()
        
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title = tk.Label(frame, text="Check Complaint Status", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        search_frame = tk.Frame(frame)
        search_frame.pack(pady=20)
        
        tk.Label(search_frame, text="Enter Complaint ID:", font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5)
        complaint_id_entry = tk.Entry(search_frame, font=("Arial", 12), width=20)
        complaint_id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        result_frame = tk.LabelFrame(frame, text="Complaint Details", font=("Arial", 12))
        result_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        result_text = scrolledtext.ScrolledText(result_frame, font=("Arial", 11), height=15, width=70)
        result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        def search():
            complaint_id = complaint_id_entry.get()
            
            if complaint_id:
                self.db.cursor.execute('''
                    SELECT c.id, c.citizen_name, c.address, z.zone_name, 
                           c.complaint_type, c.description, c.status, 
                           c.date_submitted, c.date_resolved
                    FROM complaints c
                    LEFT JOIN zones z ON c.zone_id = z.id
                    WHERE c.id = ?
                ''', (complaint_id,))
                
                complaint = self.db.cursor.fetchone()
                
                result_text.delete(1.0, tk.END)
                
                if complaint:
                    details = f"{'='*60}\n"
                    details += f"COMPLAINT DETAILS\n"
                    details += f"{'='*60}\n\n"
                    details += f"Complaint ID: {complaint[0]}\n"
                    details += f"Citizen Name: {complaint[1]}\n"
                    details += f"Address: {complaint[2]}\n"
                    details += f"Zone: {complaint[3]}\n"
                    details += f"Complaint Type: {complaint[4]}\n"
                    details += f"Description: {complaint[5]}\n\n"
                    details += f"Status: {complaint[6]}\n"
                    details += f"Date Submitted: {complaint[7]}\n"
                    
                    if complaint[8]:
                        details += f"Date Resolved: {complaint[8]}\n"
                    else:
                        details += f"Date Resolved: Not yet resolved\n"
                    
                    details += f"\n{'='*60}\n"
                    
                    result_text.insert(1.0, details)
                else:
                    result_text.insert(1.0, f"No complaint found with ID: {complaint_id}")
            else:
                messagebox.showwarning("Warning", "Please enter a Complaint ID!")
        
        btn_search = tk.Button(search_frame, text="Search", font=("Arial", 12),
                              width=15, command=search)
        btn_search.grid(row=0, column=2, padx=5, pady=5)
        
        btn_back = tk.Button(frame, text="Back to Citizen Portal", font=("Arial", 12),
                            width=25, command=self.show_citizen_menu)
        btn_back.pack(pady=10)
    
    def __del__(self):
        try:
            self.db.close()
        except:
            pass

# Main execution
if __name__ == "__main__":
    root = tk.Tk()
    app = GarbageCollectionSystem(root)
    root.mainloop()