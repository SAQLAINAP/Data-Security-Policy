import socket, ssl, threading, time, base64, hashlib
from cryptography.fernet import Fernet
import tkinter as tk
from tkinter import scrolledtext, ttk # Added ttk for modern widgets
import sys

HOST = "127.0.0.1"
PORT = 12345

# --- derive Fernet key from passphrase ---
def derive_key(passphrase):
    """Derives a safe Fernet key from a user-provided passphrase using SHA256."""
    return base64.urlsafe_b64encode(hashlib.sha256(passphrase.encode()).digest())

class SecureChatPanel:
    """Represents a single client panel with its own TLS and E2EE connection."""
    def __init__(self, parent, name, passphrase, side):
        self.name = name
        self.cipher = Fernet(derive_key(passphrase))

        # --- Style Configuration for Pink Theme ---
        s = ttk.Style()
        s.theme_use('clam')
        
        # General dark background for the whole application
        parent.configure(bg='#1e1e2d') 
        
        # Style for the main client panel frame
        s.configure('Chat.TFrame', background='#2c2c3a')
        
        # Style for the title label
        s.configure('Title.TLabel', background='#2c2c3a', foreground='#ff69b4', 
                    font=("Segoe UI", 16, "bold"))
        
        # Style for regular labels (typing status)
        s.configure('Status.TLabel', background='#2c2c3a', foreground='#da70d6', font=("Segoe UI", 10, "italic"))
        
        # Style for the Send button (Orchid background, dark text)
        s.configure('Send.TButton', background='#da70d6', foreground='#1e1e2d', 
                    font=("Segoe UI", 11, "bold"), padding=6)
        s.map('Send.TButton', background=[('active', '#ff69b4')]) # Hot Pink on hover

        # --- UI Layout ---

        # Frame for this client
        frame = ttk.Frame(parent, style='Chat.TFrame', padding=15)
        frame.pack(side=side, fill="both", expand=True, padx=10, pady=10)

        # Title
        ttk.Label(frame, text=f"CLIENT: {name.upper()}", style='Title.TLabel').pack(pady=(5, 15))

        # Chat box (keeping scrolledtext for better text area control)
        self.chat_area = scrolledtext.ScrolledText(
            frame, wrap=tk.WORD, state="disabled", width=50, height=20, 
            bg="#0f0f1c", fg="#f0f0f0", font=("Consolas", 10), bd=1, relief=tk.FLAT, padx=10, pady=10
        )
        self.chat_area.pack(padx=5, pady=5, fill='both', expand=True)

        # Add tags for custom message colors (updated to contrast the new theme)
        self.chat_area.tag_config("Alice", foreground="#aaffaa") # Mint Green
        self.chat_area.tag_config("Bob", foreground="#aaccff")   # Light Blue
        self.chat_area.tag_config("system", foreground="#ff69b4") # Hot Pink

        # Typing status
        self.typing_label = ttk.Label(frame, text="", style='Status.TLabel')
        self.typing_label.pack(pady=(5, 10))

        # Entry + Send
        entry_frame = ttk.Frame(frame, style='Chat.TFrame')
        entry_frame.pack(pady=(0, 5), fill='x')

        self.entry = ttk.Entry(entry_frame, font=("Segoe UI", 11))
        self.entry.pack(side=tk.LEFT, padx=(5, 5), fill='x', expand=True, ipady=2)
        self.entry.bind("<KeyRelease>", self.send_typing_status)

        send_btn = ttk.Button(entry_frame, text="SEND SECURELY", style='Send.TButton', command=self.send_message)
        send_btn.pack(side=tk.RIGHT, padx=(0, 5))

        # --- Network Setup ---
        try:
            context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            sock = socket.create_connection((HOST, PORT))
            self.ssock = context.wrap_socket(sock, server_hostname=HOST)

            self.add_message("[🔒] Connected via TLS. E2EE enabled.", "system")

            # Start receiver thread
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except ConnectionRefusedError:
            self.add_message("[❌] Connection failed. Is the server running?", "system")
        except Exception as e:
             self.add_message(f"[❌] Network error: {e}", "system")
             print(f"Connection error for {name}: {e}", file=sys.stderr)


    def add_message(self, msg, sender="system", self_sent=False):
        """Adds a message to the chat display."""
        self.chat_area.config(state="normal")
        
        # Apply name-based color tags
        tag_name = sender if sender in ["Alice", "Bob"] else "system"
        
        if self_sent:
            # Sender sees only the content of their message
            self.chat_area.insert(tk.END, msg + "\n", tag_name)
        else:
            # Other party sees the message with the sender prefix
            self.chat_area.insert(tk.END, msg + "\n", tag_name)
            
        self.chat_area.yview(tk.END)
        self.chat_area.config(state="disabled")

    def receive_messages(self):
        """Thread function to constantly listen for incoming encrypted data."""
        while True:
            try:
                data = self.ssock.recv(4096)
                if not data:
                    self.add_message("[🛑] Server disconnected.", "system")
                    break
                    
                msg = self.cipher.decrypt(data).decode()
                
                # Check for typing status message
                if msg.startswith("[") and msg.endswith("is typing...]"):
                    self.typing_label.config(text=msg)
                    # Clear status after 2 seconds
                    self.chat_area.after(2000, lambda: self.typing_label.config(text=""))
                else:
                    # Determine sender for message coloring
                    if "Alice:" in msg:
                        self.add_message(msg, "Alice")
                    elif "Bob:" in msg:
                        self.add_message(msg, "Bob")
                    else:
                        self.add_message(msg, "system")
            except:
                # Handle connection closure gracefully
                break

    def send_typing_status(self, event=None):
        """Sends an encrypted typing status update."""
        status_msg = f"[{self.name} is typing...]"
        encrypted = self.cipher.encrypt(status_msg.encode())
        self.ssock.sendall(encrypted)

    def send_message(self):
        """Sends the message, encrypts it, and clears the entry field."""
        msg = self.entry.get().strip()
        if msg:
            timestamp = time.strftime("%H:%M:%S")
            # The full message includes timestamp and name for the receiving end
            full_msg = f"[{timestamp}] {self.name}: {msg}"

            # Show only the core message locally for a cleaner look
            self.add_message(msg, self.name, self_sent=True)

            # Send encrypted full message
            encrypted = self.cipher.encrypt(full_msg.encode())
            self.ssock.sendall(encrypted)

            self.entry.delete(0, tk.END)

# --- Main app ---
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Secure E2EE Chat Demo")
    root.geometry("1050x650") # Slightly larger window

    passphrase = "secretpass" # Shared passphrase for E2EE

    # Two clients side by side
    SecureChatPanel(root, "Alice", passphrase, tk.LEFT)
    SecureChatPanel(root, "Bob", passphrase, tk.RIGHT)

    root.mainloop()
