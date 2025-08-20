import os
from datetime import datetime
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class AttendanceTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Attendance Tracker")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        
        # Create data directory if it doesn't exist
        os.makedirs("attendance_records", exist_ok=True)
        
        # Load employee data
        self.employees = self.load_employee_data()
        
        # UI Setup
        self.setup_ui()
        
    def setup_ui(self):
        # Styling
        style = ttk.Style()
        style.configure("TFrame", background="#f0f0f0")
        style.configure("TLabel", background="#f0f0f0", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10), padding=5)
        style.configure("Header.TLabel", font=("Arial", 12, "bold"))
        
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(header_frame, text="Employee Attendance Tracker", style="Header.TLabel").pack(side=tk.LEFT)
        
        # Date display
        self.current_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_frame = ttk.Frame(main_frame)
        date_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(date_frame, text="Date:").pack(side=tk.LEFT)
        ttk.Label(date_frame, textvariable=self.current_date).pack(side=tk.LEFT)
        
        # Employee list
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for employee list
        self.tree = ttk.Treeview(list_frame, columns=("ID", "Name", "Status"), show="headings")
        self.tree.heading("ID", text="Employee ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Status", text="Attendance Status")
        self.tree.column("ID", width=100, anchor=tk.CENTER)
        self.tree.column("Name", width=200, anchor=tk.W)
        self.tree.column("Status", width=150, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate employee list
        self.populate_employee_list()
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(button_frame, text="Mark Present", command=lambda: self.mark_attendance("Present")).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Mark Absent", command=lambda: self.mark_attendance("Absent")).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Generate Report", command=self.generate_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Add Employee", command=self.add_employee).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.refresh_data).pack(side=tk.RIGHT, padx=5)
        
    def load_employee_data(self):
        try:
            with open("employees.json", "r") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            # Create default employee data if file doesn't exist
            default_data = {
                "employees": [
                    {"id": "EMP001", "name": "John Doe"},
                    {"id": "EMP002", "name": "Jane Smith"},
                    {"id": "EMP003", "name": "Robert Johnson"},
                    {"id": "EMP004", "name": "Emily Davis"},
                    {"id": "EMP005", "name": "Michael Wilson"}
                ]
            }
            with open("employees.json", "w") as file:
                json.dump(default_data, file, indent=4)
            return default_data
    
    def populate_employee_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Get today's attendance if exists
        today_file = f"attendance_records/{self.current_date.get()}.json"
        attendance_data = {}
        if os.path.exists(today_file):
            with open(today_file, "r") as file:
                attendance_data = json.load(file)
        
        # Add employees to the list
        for emp in self.employees["employees"]:
            status = attendance_data.get(emp["id"], "Not Marked")
            self.tree.insert("", tk.END, values=(emp["id"], emp["name"], status))
    
    def mark_attendance(self, status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an employee from the list")
            return
            
        emp_id = self.tree.item(selected[0])["values"][0]
        
        # Load or create today's attendance file
        today_file = f"attendance_records/{self.current_date.get()}.json"
        try:
            with open(today_file, "r") as file:
                attendance_data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            attendance_data = {}
            
        # Update attendance
        attendance_data[emp_id] = status
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        attendance_data[f"{emp_id}_timestamp"] = timestamp
        
        # Save back to file
        with open(today_file, "w") as file:
            json.dump(attendance_data, file, indent=4)
            
        # Update UI
        self.tree.item(selected[0], values=(
            self.tree.item(selected[0])["values"][0],
            self.tree.item(selected[0])["values"][1],
            status
        ))
        
        messagebox.showinfo("Success", f"Attendance marked as {status} for employee {emp_id}")
    
    def generate_report(self):
        # Get selected date (in this simple version, we'll use today)
        date = self.current_date.get()
        report_file = f"attendance_records/{date}.json"
        
        if not os.path.exists(report_file):
            messagebox.showwarning("No Data", f"No attendance data found for {date}")
            return
            
        # Load attendance data
        with open(report_file, "r") as file:
            attendance_data = json.load(file)
            
        # Create report window
        report_window = tk.Toplevel(self.root)
        report_window.title(f"Attendance Report - {date}")
        report_window.geometry("600x400")
        
        # Report text
        report_text = tk.Text(report_window, wrap=tk.WORD, font=("Arial", 10))
        scrollbar = ttk.Scrollbar(report_window, orient=tk.VERTICAL, command=report_text.yview)
        report_text.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        report_text.pack(fill=tk.BOTH, expand=True)
        
        # Generate report content
        report_text.insert(tk.END, f"Attendance Report for {date}\n")
        report_text.insert(tk.END, "="*40 + "\n\n")
        
        present_count = 0
        absent_count = 0
        not_marked_count = 0
        
        for emp in self.employees["employees"]:
            status = attendance_data.get(emp["id"], "Not Marked")
            timestamp = attendance_data.get(f"{emp['id']}_timestamp", "N/A")
            
            report_text.insert(tk.END, f"{emp['id']} - {emp['name']}\n")
            report_text.insert(tk.END, f"Status: {status}\n")
            if status != "Not Marked":
                report_text.insert(tk.END, f"Time: {timestamp}\n")
            report_text.insert(tk.END, "-"*30 + "\n")
            
            if status == "Present":
                present_count += 1
            elif status == "Absent":
                absent_count += 1
            else:
                not_marked_count += 1
                
        report_text.insert(tk.END, "\nSummary:\n")
        report_text.insert(tk.END, f"Present: {present_count}\n")
        report_text.insert(tk.END, f"Absent: {absent_count}\n")
        report_text.insert(tk.END, f"Not Marked: {not_marked_count}\n")
        report_text.insert(tk.END, f"Total Employees: {len(self.employees['employees'])}\n")
        
        # Disable editing
        report_text.config(state=tk.DISABLED)
        
        # Add save button
        save_frame = ttk.Frame(report_window)
        save_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(save_frame, text="Save Report", command=lambda: self.save_report(report_text.get("1.0", tk.END), date)).pack(pady=5)
    
    def save_report(self, report_text, date):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=f"Attendance_Report_{date}.txt"
        )
        
        if file_path:
            with open(file_path, "w") as file:
                file.write(report_text)
            messagebox.showinfo("Success", f"Report saved successfully to {file_path}")
    
    def add_employee(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add New Employee")
        add_window.geometry("300x200")
        
        ttk.Label(add_window, text="Employee ID:").pack(pady=(10, 0))
        id_entry = ttk.Entry(add_window)
        id_entry.pack(pady=5)
        
        ttk.Label(add_window, text="Employee Name:").pack(pady=(10, 0))
        name_entry = ttk.Entry(add_window)
        name_entry.pack(pady=5)
        
        def save_employee():
            emp_id = id_entry.get().strip()
            emp_name = name_entry.get().strip()
            
            if not emp_id or not emp_name:
                messagebox.showwarning("Invalid Input", "Please enter both ID and Name")
                return
                
            # Check if ID already exists
            for emp in self.employees["employees"]:
                if emp["id"] == emp_id:
                    messagebox.showwarning("Duplicate ID", f"Employee with ID {emp_id} already exists")
                    return
                    
            # Add new employee
            self.employees["employees"].append({"id": emp_id, "name": emp_name})
            
            # Save to file
            with open("employees.json", "w") as file:
                json.dump(self.employees, file, indent=4)
                
            messagebox.showinfo("Success", "Employee added successfully")
            self.populate_employee_list()
            add_window.destroy()
            
        ttk.Button(add_window, text="Save", command=save_employee).pack(pady=10)
    
    def refresh_data(self):
        self.employees = self.load_employee_data()
        self.populate_employee_list()
        messagebox.showinfo("Refreshed", "Employee data has been refreshed")

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceTracker(root)
    root.mainloop()