import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import hashlib, time, itertools, string, csv, threading

# ---------- Password Strength Checker ----------
def check_strength(password):
    if len(password) < 6:
        return "Weak", "Your password is too short and easy to guess.", "#ef4444" # Red
    elif len(password) < 10 or not (any(c.isdigit() for c in password) and any(c.isalpha() for c in password)):
        return "Medium", "Your password is okay, but can be improved (try longer length or special chars).", "#f59e0b" # Amber
    else:
        if any(c in string.punctuation for c in password):
            return "Strong", "Great! Your password is strong and safe.", "#10b981" # Emerald Green
        return "Medium", "Good length, but add some special characters for maximum security.", "#f59e0b" # Amber

# ---------- Global Variables and UI References ----------
root = tk.Tk()
result_text = None
summary_label = None
progress_var = tk.DoubleVar()

# ---------- Dictionary Attack ----------
def run_dictionary_attack(dict_input_entry, input_type_var, algo_var, dict_wordlist_entry):
    input_val = dict_input_entry.get().strip()
    input_type = input_type_var.get()
    algo = algo_var.get()
    wordlist = dict_wordlist_entry.get().strip()

    result_text.delete(1.0, tk.END)
    summary_label.config(text="", background='#1e293b') # Clear summary

    try:
        with open(wordlist, "r", encoding="utf-8", errors="ignore") as f:
            words = [w.strip() for w in f.readlines()]
    except:
        messagebox.showerror("Error", "Could not open wordlist file. Please check the path.")
        return

    # determine target hash
    if input_type == "Word":
        try:
            target_hash = getattr(hashlib, algo)(input_val.encode()).hexdigest()
            result_text.insert(tk.END, f"[INFO] Hashed input word '{input_val}' using {algo}: {target_hash}\n\n", "info")
        except AttributeError:
            messagebox.showerror("Error", f"Hash algorithm '{algo}' not supported.")
            return
    else:
        target_hash = input_val

    tested = 0
    start_time = time.time()
    for word in words:
        try:
            hashed = getattr(hashlib, algo)(word.encode()).hexdigest()
        except AttributeError:
             # Should be caught by the block above, but as a safeguard
             result_text.insert(tk.END, f"[ERROR] Hash algorithm '{algo}' failed.\n", "error")
             break

        tested += 1
        if tested % 5000 == 0:
            result_text.insert(tk.END, f"[PROGRESS] Tested {tested} words in {time.time() - start_time:.2f}s...\n", "progress")
            result_text.yview(tk.END)
            root.update_idletasks() # Keep UI responsive

        if hashed == target_hash:
            elapsed = time.time() - start_time
            result_text.insert(tk.END, f"✅ CRACKED! Password: {word}\n", "success")
            result_text.insert(tk.END, f"Total attempts: {tested}, Time taken: {elapsed:.2f}s\n", "success")
            summary_label.config(
                text=f"✅ Password CRACKED → {word}",
                background="#10b981", fg="white"
            )
            return

    elapsed = time.time() - start_time
    result_text.insert(tk.END, f"\n❌ NOT FOUND in dictionary. Tested {tested} words in {elapsed:.2f}s.\n", "error")
    summary_label.config(
        text="❌ Password NOT FOUND in dictionary list",
        background="#ef4444", fg="white"
    )

# ---------- Brute Force Simulation ----------
def run_bruteforce(brute_entry, maxlen_spin):
    target = brute_entry.get().strip()
    try:
        max_len = int(maxlen_spin.get())
        if max_len > 8:
            messagebox.showwarning("Warning", "Max length set too high (8+). This will take a very long time and may freeze your computer.")
    except ValueError:
        messagebox.showerror("Error", "Max length must be an integer.")
        return

    charset = string.ascii_letters + string.digits

    result_text.delete(1.0, tk.END)
    summary_label.config(text="", background='#1e293b')

    def worker():
        start_time = time.time()
        attempts = 0
        found = False

        progress_var.set(0)

        for length in range(1, max_len + 1):
            if found: break
            
            total_possibilities = len(charset) ** length
            
            result_text.insert(tk.END, f"[LENGTH {length}] Starting brute force for length {length} (Total attempts: {total_possibilities})...\n", "info")
            root.update_idletasks()

            for i, guess in enumerate(itertools.product(charset, repeat=length)):
                attempts += 1
                guess_word = ''.join(guess)
                
                # Update progress bar every 10,000 attempts or when a percentage is hit
                if i % 10000 == 0:
                    current_progress = (i / total_possibilities) * 100
                    # Ensure progress doesn't jump backward if percentage is reset
                    progress_var.set(current_progress) 
                    root.update_idletasks()

                if guess_word == target:
                    elapsed = time.time() - start_time
                    progress_var.set(100)
                    result_text.insert(tk.END, f"\n✅ Brute-force success! Password: {guess_word}\n", "success")
                    result_text.insert(tk.END, f"Attempts: {attempts}, Time: {elapsed:.2f}s\n", "success")
                    summary_label.config(
                        text=f"✅ Brute Force SUCCESS → {guess_word}\nTime taken: {elapsed:.2f}s",
                        background="#10b981", fg="white"
                    )
                    found = True
                    return

        if not found:
            elapsed = time.time() - start_time
            progress_var.set(100)
            result_text.insert(tk.END, f"\n❌ Failed to brute-force within length {max_len}.\n", "error")
            result_text.insert(tk.END, f"Attempts: {attempts}, Time: {elapsed:.2f}s\n", "error")
            summary_label.config(
                text=f"❌ Brute Force FAILED (Max length {max_len})",
                background="#ef4444", fg="white"
            )

    threading.Thread(target=worker, daemon=True).start()

# ---------- Strength Checker ----------
def check_password_strength(strength_entry):
    pwd = strength_entry.get().strip()
    if not pwd:
        result_text.delete(1.0, tk.END)
        summary_label.config(text="Enter a password to check its strength.", background="#1e293b")
        return

    result, msg, color = check_strength(pwd)

    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, f"{msg}\n", "info")

    summary_label.config(
        text=f"Password Strength: {result}",
        background=color, fg="white"
    )

# ---------- Export Results ----------
def export_results(filetype):
    content = result_text.get(1.0, tk.END).strip()
    if not content:
        messagebox.showinfo("No Data", "No results to export!")
        return

    filetypes = [("Text Files", "*.txt")] if filetype == "txt" else [("CSV Files", "*.csv")]
    filename = filedialog.asksaveasfilename(defaultextension=f".{filetype}", filetypes=filetypes)

    if not filename:
        return

    try:
        if filetype == "txt":
            with open(filename, "w", encoding="utf-8") as f:
                f.write("Password Security Tool Report\n" + "="*30 + "\n\n")
                f.write(content)
        elif filetype == "csv":
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Time", "Log Entry"])
                # Simple parsing for log-style text
                for line in content.split("\n"):
                    if line.startswith("["):
                        writer.writerow(["", line])
                    else:
                        writer.writerow(["", line])

        messagebox.showinfo("Exported", f"Results exported to {filename}")
    except Exception as e:
        messagebox.showerror("Export Error", f"Failed to export file: {e}")

# ---------- GUI Setup ----------
def setup_gui():
    global root, result_text, summary_label

    root.title("🔐 Password Security Analyzer")
    root.geometry("800x750")

    # --- Modern Dark Theme Style ---
    style = ttk.Style()
    style.theme_use('clam')
    
    # Configure main background
    root.configure(bg='#0f172a') 
    
    # Configure frames and Notebook
    style.configure('TFrame', background='#0f172a')
    style.configure('TNotebook', background='#0f172a', borderwidth=0)
    style.configure('TNotebook.Tab', background='#1e293b', foreground='#94a3b8', padding=[10, 5], 
                    font=("Segoe UI", 11, "bold"))
    style.map('TNotebook.Tab', background=[('selected', '#0f172a')], foreground=[('selected', '#ffffff')])

    # Configure labels and buttons
    style.configure('TLabel', background='#0f172a', foreground='#f1f5f9', font=("Segoe UI", 10))
    style.configure('TEntry', fieldbackground='#334155', foreground='#f1f5f9', borderwidth=0, padding=5)
    style.configure('TCombobox', fieldbackground='#334155', foreground='#f1f5f9')
    
    style.configure('Run.TButton', background='#1d4ed8', foreground='white', font=("Segoe UI", 11, "bold"), borderwidth=0)
    style.map('Run.TButton', background=[('active', '#3b82f6')])
    
    style.configure('Export.TButton', background='#475569', foreground='white', font=("Segoe UI", 10))
    style.map('Export.TButton', background=[('active', '#64748b')])


    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # --- Tab Frames ---
    frame1 = ttk.Frame(notebook)
    frame2 = ttk.Frame(notebook)
    frame3 = ttk.Frame(notebook)
    notebook.add(frame1, text="  Strength Checker  ")
    notebook.add(frame2, text="  Dictionary Attack  ")
    notebook.add(frame3, text="  Brute Force Sim  ")

    # --- Strength Checker Tab (Centered) ---
    strength_entry = tk.Entry(frame1, width=40, font=("Arial", 14), bg='#334155', fg='white', insertbackground='white')
    ttk.Label(frame1, text="Enter Password to Analyze:", font=("Segoe UI", 12, "bold")).pack(pady=(40, 5))
    strength_entry.pack(pady=10, ipady=5)
    
    ttk.Button(frame1, text="Check Security Level", command=lambda: check_password_strength(strength_entry), style='Run.TButton').pack(pady=20, ipadx=10, ipady=5)

    # --- Dictionary Attack Tab (Grid Layout for clarity) ---
    input_type_var = tk.StringVar(value="Hash")
    algo_var = tk.StringVar(value="sha256")
    dict_input_entry = tk.Entry(frame2, width=60, font=("Arial", 11), bg='#334155', fg='white', insertbackground='white')
    dict_wordlist_entry = tk.Entry(frame2, width=60, font=("Arial", 11), bg='#334155', fg='white', insertbackground='white')

    # Helper function for grid placement
    def place_input(row, label_text, widget, span=2):
        ttk.Label(frame2, text=label_text, font=("Segoe UI", 11)).grid(row=row, column=0, sticky='w', padx=10, pady=5)
        widget.grid(row=row, column=1, columnspan=span, sticky='ew', padx=10, pady=5)

    frame2.columnconfigure(1, weight=1)

    place_input(0, "Input Type:", ttk.Combobox(frame2, textvariable=input_type_var, values=["Word", "Hash"], width=15, font=("Segoe UI", 11)))
    place_input(1, "Enter Hash/Word:", dict_input_entry)
    place_input(2, "Hash Algorithm:", ttk.Combobox(frame2, textvariable=algo_var, values=hashlib.algorithms_available, width=15, font=("Segoe UI", 11)))
    place_input(3, "Wordlist Path:", dict_wordlist_entry)
    
    ttk.Button(frame2, text="RUN DICTIONARY ATTACK", command=lambda: threading.Thread(target=run_dictionary_attack, args=(dict_input_entry, input_type_var, algo_var, dict_wordlist_entry), daemon=True).start(), style='Run.TButton').grid(row=4, column=0, columnspan=2, pady=20, ipadx=10, ipady=5)

    # --- Brute Force Tab ---
    brute_entry = tk.Entry(frame3, width=40, font=("Arial", 14), bg='#334155', fg='white', insertbackground='white')
    maxlen_spin = ttk.Spinbox(frame3, from_=1, to=8, width=5, textvariable=tk.StringVar(value=4), font=("Segoe UI", 11))

    ttk.Label(frame3, text="Target Password (for simulation):", font=("Segoe UI", 12, "bold")).pack(pady=(40, 5))
    brute_entry.pack(pady=5, ipady=5)

    ttk.Label(frame3, text="Maximum Length:", font=("Segoe UI", 12)).pack(pady=5)
    maxlen_spin.pack(pady=5)

    ttk.Button(frame3, text="START BRUTE FORCE SIMULATION", command=lambda: run_bruteforce(brute_entry, maxlen_spin), style='Run.TButton').pack(pady=20, ipadx=10, ipady=5)

    # Progress bar (more visible)
    progress = ttk.Progressbar(frame3, maximum=100, variable=progress_var, style="TProgressbar")
    progress.pack(pady=10, fill="x", padx=20)
    
    style.configure("TProgressbar", background="#10b981", troughcolor="#334155")
    
    # --- Results & Export (common section) ---
    result_frame = ttk.Frame(root)
    result_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    ttk.Label(result_frame, text="ANALYSIS LOG:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
    
    # Text widget for results (styled)
    result_text = scrolledtext.ScrolledText(result_frame, height=12, font=("Consolas", 10), 
                                            bg='#0f172a', fg='#f1f5f9', insertbackground='white', 
                                            bd=0, relief=tk.FLAT, padx=10, pady=10)
    result_text.pack(fill="both", expand=True, padx=5, pady=5)
    
    # Configure tags for color-coded logging
    result_text.tag_config("success", foreground="#10b981", font=("Consolas", 10, "bold")) # Green
    result_text.tag_config("error", foreground="#ef4444", font=("Consolas", 10, "bold"))   # Red
    result_text.tag_config("info", foreground="#3b82f6")     # Blue
    result_text.tag_config("progress", foreground="#f59e0b") # Amber

    # Summary Label (Full width, dynamic background)
    summary_label = tk.Label(result_frame, text="Security Analysis Ready", 
                             background="#334155", fg="white", font=("Segoe UI", 16, "bold"), pady=15)
    summary_label.pack(fill="x", pady=10, padx=5)

    # Export Buttons
    export_frame = ttk.Frame(result_frame)
    export_frame.pack(fill="x", pady=(0, 10))
    
    ttk.Button(export_frame, text="Export Log (.TXT)", command=lambda: export_results("txt"), style='Export.TButton').pack(side="left", padx=10, pady=5)
    ttk.Button(export_frame, text="Export Log (.CSV)", command=lambda: export_results("csv"), style='Export.TButton').pack(side="left", padx=10, pady=5)


    root.mainloop()

if __name__ == "__main__":
    setup_gui()
