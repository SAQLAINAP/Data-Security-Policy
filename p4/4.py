# import tkinter as tk
# from tkinter import filedialog, messagebox, scrolledtext
# import os
# import re

# # -------------------------
# # Define patterns with severity
# vuln_patterns = {
#     "Use of eval()": {"pattern": r"\beval\(", "severity": "Critical", "suggestion": "Use ast.literal_eval() instead"},
#     "Use of exec()": {"pattern": r"\bexec\(", "severity": "Critical", "suggestion": "Avoid using exec()"},
#     "Hardcoded password": {"pattern": r"(password|passwd|secret|apikey)\s*=\s*['\"].+['\"]",
#                            "severity": "High", "suggestion": "Use environment variables or config files"},
#     "SQL Injection Risk": {"pattern": r"(SELECT|INSERT|UPDATE|DELETE).*\+.*['\"]",
#                            "severity": "Medium", "suggestion": "Use parameterized queries"},
#     "Use of os.system": {"pattern": r"os\.system\(", "severity": "High", "suggestion": "Use subprocess with sanitization"},
#     "Use of subprocess without sanitization": {"pattern": r"subprocess\.(call|Popen|run)\(", "severity": "High",
#                                                "suggestion": "Ensure proper sanitization"},
# }

# supported_extensions = ['.py', '.js', '.php', '.java', '.c', '.cpp', '.rb']

# # -------------------------
# def scan_code(file_path):
#     vulnerabilities_found = []
#     try:
#         with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
#             lines = f.readlines()
#     except Exception as e:
#         return []

#     for i, line in enumerate(lines, start=1):
#         for vuln, info in vuln_patterns.items():
#             if re.search(info["pattern"], line, re.IGNORECASE):
#                 # Get context lines (2 before, 2 after)
#                 start = max(0, i-3)
#                 end = min(len(lines), i+2)
#                 context = "".join(lines[start:end]).strip()
#                 vulnerabilities_found.append({
#                     "file": file_path,
#                     "line": i,
#                     "type": vuln,
#                     "severity": info["severity"],
#                     "code": line.strip(),
#                     "context": context,
#                     "suggestion": info["suggestion"]
#                 })
#     return vulnerabilities_found

# def scan_directory(directory):
#     all_vulnerabilities = []
#     for root, _, files in os.walk(directory):
#         for file in files:
#             if any(file.endswith(ext) for ext in supported_extensions):
#                 file_path = os.path.join(root, file)
#                 vulns = scan_code(file_path)
#                 all_vulnerabilities.extend(vulns)
#     return all_vulnerabilities

# # -------------------------
# # GUI
# class VulnerabilityScannerGUI:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("🛡 Vulnerability Analyzer Tool")
#         self.root.geometry("1000x700")
#         self.root.configure(bg="#0f1724")

#         # Top controls
#         control_frame = tk.Frame(root, bg="#091025", pady=10)
#         control_frame.pack(fill='x')

#         tk.Label(control_frame, text="Vulnerability Analyzer", bg="#091025", fg="#9ecbff",
#                  font=("Segoe UI", 16, "bold")).pack(side='left', padx=10)

#         tk.Button(control_frame, text="Scan File", command=self.select_file,
#                   bg="#10b981", fg="#fff", font=("Segoe UI", 11, "bold")).pack(side='left', padx=10)
#         tk.Button(control_frame, text="Scan Directory", command=self.select_directory,
#                   bg="#3b82f6", fg="#fff", font=("Segoe UI", 11, "bold")).pack(side='left', padx=10)
#         tk.Button(control_frame, text="Clear Results", command=self.clear_results,
#                   bg="#ef4444", fg="#fff", font=("Segoe UI", 11, "bold")).pack(side='left', padx=10)

#         # Scrollable frame for results
#         self.canvas = tk.Canvas(root, bg="#071020")
#         self.scroll_frame = tk.Frame(self.canvas, bg="#071020")
#         self.scrollbar = tk.Scrollbar(root, orient="vertical", command=self.canvas.yview)
#         self.canvas.configure(yscrollcommand=self.scrollbar.set)

#         self.scrollbar.pack(side='right', fill='y')
#         self.canvas.pack(side='left', fill='both', expand=True)
#         self.canvas.create_window((0, 0), window=self.scroll_frame, anchor='nw')
#         self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

#     def clear_results(self):
#         for widget in self.scroll_frame.winfo_children():
#             widget.destroy()

#     def display_vulnerability(self, vuln):
#         # Each vulnerability in its own frame
#         frame = tk.LabelFrame(self.scroll_frame, text=f"{vuln['severity']} - {vuln['type']}", 
#                               bg="#0b1220", fg="#f0f0f0", font=("Segoe UI", 10, "bold"), padx=8, pady=8)
#         frame.pack(fill='x', padx=10, pady=6)

#         tk.Label(frame, text=f"File: {vuln['file']}", bg="#0b1220", fg="#a5f3fc", anchor='w', font=("Segoe UI", 10, "bold")).pack(fill='x')
#         tk.Label(frame, text=f"Line: {vuln['line']}", bg="#0b1220", fg="#a5f3fc").pack(anchor='w')
#         tk.Label(frame, text=f"Code: {vuln['code']}", bg="#0b1220", fg="#ffedd5").pack(anchor='w')
#         tk.Label(frame, text="Context:", bg="#0b1220", fg="#c7d2fe", font=("Segoe UI", 9, "italic")).pack(anchor='w', pady=(4,0))
#         ctx_box = scrolledtext.ScrolledText(frame, height=5, bg="#020202", fg="#f9f5ff", font=("Consolas", 10))
#         ctx_box.insert(tk.END, vuln['context'])
#         ctx_box.configure(state='disabled')
#         ctx_box.pack(fill='x', pady=2)
#         tk.Label(frame, text=f"Suggestion: {vuln['suggestion']}", bg="#0b1220", fg="#6ee7b7", font=("Segoe UI", 9, "italic")).pack(anchor='w', pady=(2,0))

#     def scan_and_display(self, path):
#         self.clear_results()
#         if os.path.isfile(path):
#             results = scan_code(path)
#         else:
#             results = scan_directory(path)
        
#         if results:
#             for vuln in results:
#                 self.display_vulnerability(vuln)
#         else:
#             messagebox.showinfo("Scan Complete", "No vulnerabilities found!")

#     def select_file(self):
#         path = filedialog.askopenfilename(title="Select a file")
#         if path:
#             self.scan_and_display(path)

#     def select_directory(self):
#         path = filedialog.askdirectory(title="Select a directory")
#         if path:
#             self.scan_and_display(path)

# # -------------------------
# if __name__ == "__main__":
#     root = tk.Tk()
#     app = VulnerabilityScannerGUI(root)
#     root.mainloop()


import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os
import re
from concurrent.futures import ThreadPoolExecutor

# -------------------------
# Define patterns with severity
vuln_patterns = {
    "Use of eval()": {
        "pattern": r"\beval\(",
        "severity": "Critical",
        "suggestion": "Use ast.literal_eval() instead"
    },
    "Use of exec()": {
        "pattern": r"\bexec\(",
        "severity": "Critical",
        "suggestion": "Avoid using exec()"
    },
    "Hardcoded password": {
        "pattern": r"(password|passwd|secret|apikey)\s*=\s*['\"].+['\"]",
        "severity": "High",
        "suggestion": "Use environment variables or config files"
    },
    "SQL Injection Risk": {
        "pattern": r"(SELECT|INSERT|UPDATE|DELETE).*\+.*['\"]",
        "severity": "Medium",
        "suggestion": "Use parameterized queries"
    },
    "Use of os.system": {
        "pattern": r"os\.system\(",
        "severity": "High",
        "suggestion": "Use subprocess with sanitization"
    },
    "Use of subprocess without sanitization": {
        "pattern": r"subprocess\.(call|Popen|run)\(",
        "severity": "High",
        "suggestion": "Ensure proper sanitization"
    },
}

supported_extensions = ['.py', '.js', '.php', '.java', '.c', '.cpp', '.rb']

# -------------------------
def scan_code(file_path):
    vulnerabilities_found = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception as e:
        return []

    for i, line in enumerate(lines, start=1):
        for vuln, info in vuln_patterns.items():
            if re.search(info["pattern"], line, re.IGNORECASE):
                start = max(0, i-3)
                end = min(len(lines), i+2)
                context = "".join(lines[start:end]).strip()
                vulnerabilities_found.append({
                    "file": file_path,
                    "line": i,
                    "type": vuln,
                    "severity": info["severity"],
                    "code": line.strip(),
                    "context": context,
                    "suggestion": info["suggestion"]
                })
    return vulnerabilities_found

def scan_directory(directory, status_callback):
    all_vulnerabilities = []
    for root, _, files in os.walk(directory):
        for file in files:
            if any(file.endswith(ext) for ext in supported_extensions):
                file_path = os.path.join(root, file)
                status_callback(f"Scanning: {file_path}")
                vulns = scan_code(file_path)
                all_vulnerabilities.extend(vulns)
                status_callback(f"Found {len(all_vulnerabilities)} vulnerabilities...")
    return all_vulnerabilities

# -------------------------
# GUI
class VulnerabilityScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🛡️ Vulnerability Analyzer Tool")
        self.root.geometry("1000x700")
        self.root.configure(bg="#0f1724")

        # Modern UI with ttk
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TFrame", background="#091025")
        self.style.configure("TButton", background="#1e293b", foreground="#fff", font=("Segoe UI", 11, "bold"))
        self.style.map("TButton", background=[('active', '#334155')])
        self.style.configure("TLabel", background="#091025", foreground="#9ecbff")
        self.style.configure("TNotebook", background="#091025", borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#1e293b", foreground="#9ecbff", font=("Segoe UI", 11, "bold"))
        self.style.map("TNotebook.Tab", background=[('selected', '#091025')], foreground=[('selected', '#fff')])

        self.executor = ThreadPoolExecutor(max_workers=1)

        # Top controls
        control_frame = ttk.Frame(root)
        control_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(
            control_frame,
            text="Vulnerability Analyzer",
            font=("Segoe UI", 16, "bold")
        ).pack(side='left')

        self.scan_button_frame = ttk.Frame(control_frame)
        self.scan_button_frame.pack(side='right')

        ttk.Button(
            self.scan_button_frame,
            text="Scan File",
            command=self.select_file
        ).pack(side='left', padx=5)

        ttk.Button(
            self.scan_button_frame,
            text="Scan Directory",
            command=self.select_directory
        ).pack(side='left', padx=5)

        # Tabbed results area
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=5)

        # Status Bar
        self.status_bar = ttk.Label(
            root,
            text="Ready to scan...",
            relief=tk.SUNKEN,
            anchor='w'
        )
        self.status_bar.pack(side='bottom', fill='x')

    def clear_all_tabs(self):
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)

    def create_results_tab(self, path):
        tab = ttk.Frame(self.notebook, padding=10)
        tab_name = os.path.basename(path) if os.path.isfile(path) else "Directory Scan"
        self.notebook.add(tab, text=tab_name)

        # Summary frame
        summary_frame = ttk.Frame(tab)
        summary_frame.pack(fill='x', pady=(0, 10))

        self.summary_label = ttk.Label(summary_frame, text="Scanning...")
        self.summary_label.pack(side='left', padx=5)

        ttk.Button(
            summary_frame,
            text="Save Report",
            command=lambda: self.save_report(self.current_results)
        ).pack(side='right')

        # Scrollable area for vulnerabilities
        canvas = tk.Canvas(tab, bg="#071020")
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#071020")
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return scrollable_frame, self.summary_label

    def display_vulnerability(self, frame, vuln):
        colors = {"Critical": "#ef4444", "High": "#f97316", "Medium": "#facc15"}
        text_color = colors.get(vuln['severity'], "#cbd5e1")

        vuln_frame = tk.LabelFrame(
            frame,
            text=f"{vuln['severity']} - {vuln['type']}",
            bg="#0b1220",
            fg=text_color,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8
        )
        vuln_frame.pack(fill='x', padx=10, pady=6)

        tk.Label(
            vuln_frame,
            text=f"File: {vuln['file']}",
            bg="#0b1220",
            fg="#a5f3fc",
            anchor='w',
            font=("Segoe UI", 10, "bold")
        ).pack(fill='x')

        tk.Label(
            vuln_frame,
            text=f"Line: {vuln['line']}",
            bg="#0b1220",
            fg="#a5f3fc"
        ).pack(anchor='w')

        tk.Label(
            vuln_frame,
            text=f"Code: {vuln['code']}",
            bg="#0b1220",
            fg="#ffedd5"
        ).pack(anchor='w')

        tk.Label(
            vuln_frame,
            text="Context:",
            bg="#0b1220",
            fg="#c7d2fe",
            font=("Segoe UI", 9, "italic")
        ).pack(anchor='w', pady=(4, 0))

        ctx_box = scrolledtext.ScrolledText(
            vuln_frame,
            height=5,
            bg="#020202",
            fg="#f9f5ff",
            font=("Consolas", 10)
        )
        ctx_box.insert(tk.END, vuln['context'])
        ctx_box.configure(state='disabled')
        ctx_box.pack(fill='x', pady=2)

        tk.Label(
            vuln_frame,
            text=f"Suggestion: {vuln['suggestion']}",
            bg="#0b1220",
            fg="#6ee7b7",
            font=("Segoe UI", 9, "italic")
        ).pack(anchor='w', pady=(2, 0))

    def update_status(self, message):
        self.status_bar.config(text=message)
        self.root.update_idletasks()

    def show_results(self, future, scroll_frame, summary_label):
        try:
            results = future.result()
            self.current_results = results
            self.update_status("Scan complete!")
            if results:
                for vuln in sorted(results, key=lambda v: ("Critical", "High", "Medium").index(v['severity'])):
                    self.display_vulnerability(scroll_frame, vuln)

                severity_counts = {}
                for vuln in results:
                    severity = vuln['severity']
                    severity_counts[severity] = severity_counts.get(severity, 0) + 1

                summary_text = "Vulnerabilities Found: "
                for sev in ["Critical", "High", "Medium"]:
                    if sev in severity_counts:
                        summary_text += f"{sev}: {severity_counts[sev]} | "
                summary_label.config(text=summary_text.strip(" | "))
            else:
                messagebox.showinfo("Scan Complete", "No vulnerabilities found!")
                summary_label.config(text="No vulnerabilities found.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during scanning: {e}")
            self.update_status("Scan failed.")

    def save_report(self, results):
        if not results:
            messagebox.showinfo("Save Report", "No results to save.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Scan Report"
        )

        if not file_path:
            return

        try:
            with open(file_path, "w") as f:
                f.write("Vulnerability Scan Report\n")
                f.write("=" * 50 + "\n\n")

                sorted_results = sorted(results, key=lambda v: ("Critical", "High", "Medium").index(v['severity']))

                for vuln in sorted_results:
                    f.write(f"Vulnerability Type: {vuln['type']}\n")
                    f.write(f"Severity: {vuln['severity']}\n")
                    f.write(f"File: {vuln['file']}\n")
                    f.write(f"Line: {vuln['line']}\n")
                    f.write(f"Code: {vuln['code']}\n")
                    f.write(f"Context:\n{vuln['context']}\n")
                    f.write(f"Suggestion: {vuln['suggestion']}\n")
                    f.write("-" * 50 + "\n\n")

            messagebox.showinfo("Save Report", "Report saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save report: {e}")

    def scan_file_async(self, path):
        self.clear_all_tabs()
        scroll_frame, summary_label = self.create_results_tab(path)
        future = self.executor.submit(scan_code, path)
        future.add_done_callback(lambda f: self.show_results(f, scroll_frame, summary_label))

    def scan_directory_async(self, path):
        self.clear_all_tabs()
        scroll_frame, summary_label = self.create_results_tab(path)
        future = self.executor.submit(scan_directory, path, self.update_status)
        future.add_done_callback(lambda f: self.show_results(f, scroll_frame, summary_label))

    def select_file(self):
        path = filedialog.askopenfilename(title="Select a file")
        if path:
            self.update_status(f"Scanning file: {os.path.basename(path)}...")
            self.scan_file_async(path)

    def select_directory(self):
        path = filedialog.askdirectory(title="Select a directory")
        if path:
            self.update_status(f"Scanning directory: {os.path.basename(path)}...")
            self.scan_directory_async(path)

# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = VulnerabilityScannerGUI(root)
    root.mainloop()
