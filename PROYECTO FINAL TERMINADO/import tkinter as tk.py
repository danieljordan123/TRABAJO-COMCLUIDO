import tkinter as tk
from tkinter import messagebox

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio de Sesión")
        self.root.geometry("300x200")
        self.root.configure(bg='lightblue')

        # Create frame for login elements
        self.frame = tk.Frame(root, bg='lightblue')
        self.frame.pack(pady=20)

        # Username field
        self.lbl_usuario = tk.Label(self.frame, text="Usuario:", bg='lightblue')
        self.lbl_usuario.grid(row=0, column=0, pady=5, padx=5)
        self.entry_usuario = tk.Entry(self.frame)
        self.entry_usuario.grid(row=0, column=1, pady=5)

        # Password field
        self.lbl_password = tk.Label(self.frame, text="Contraseña:", bg='lightblue')
        self.lbl_password.grid(row=1, column=0, pady=5, padx=5)
        self.entry_password = tk.Entry(self.frame, show="*")
        self.entry_password.grid(row=1, column=1, pady=5)

        # Buttons frame
        self.button_frame = tk.Frame(root, bg='lightblue')
        self.button_frame.pack(pady=10)

        # Login button
        self.btn_ingresar = tk.Button(self.button_frame, text="Ingresar", command=self.login)
        self.btn_ingresar.pack(side=tk.LEFT, padx=5)

        # Exit button
        self.btn_salir = tk.Button(self.button_frame, text="Salir", command=self.root.quit)
        self.btn_salir.pack(side=tk.LEFT, padx=5)

    def login(self):
        username = self.entry_usuario.get()
        password = self.entry_password.get()
        
        # Here you can add your authentication logic
        if username == "admin" and password == "1234":
            messagebox.showinfo("Success", "Login successful!")
        else:
            messagebox.showerror("Error", "Invalid credentials")

if __name__ == "__main__":
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()