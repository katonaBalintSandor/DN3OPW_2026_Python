import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter
from app.controllers.auth_controller import AuthController
from app.views.login_view import LoginView
import re

def is_password_strong(password: str) -> bool:
    if len(password) < 8:
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[\W_]", password):
        return False
    return True

class RegisterView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None):
        super().__init__(master, fg_color="transparent")
        self.app = app_reference
        self.controller = AuthController()

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg_path = "assets/images/backgrounds/welcome.jpg"
        bg_img = Image.open(bg_path)
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=6))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.55)

        self.bg_image = ctk.CTkImage(light_image=dark_bg, dark_image=dark_bg, size=(1920, 1080))
        self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        self.bg_label.grid(row=0, column=0, sticky="nsew")

        self.glass = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=20, border_width=1, border_color="#DDE6EE")
        self.glass.grid(row=0, column=0, sticky="nsew", padx=260, pady=140)
        self.glass.grid_rowconfigure(list(range(0, 12)), weight=1)
        self.glass.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.glass, fg_color="#E8EEF3", corner_radius=14, border_width=1, border_color="#DDE6EE")
        header.grid(row=0, column=0, padx=40, pady=(25,10), sticky="ew")

        ctk.CTkLabel(header, text="Regisztráció", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1e1e1e").pack(pady=12)

        def field(row, placeholder, **kwargs):
            entry = ctk.CTkEntry(self.glass, placeholder_text=placeholder, height=38, corner_radius=10, border_color="#DDE6EE",**kwargs)
            entry.grid(row=row, column=0, padx=50, pady=4, sticky="ew")
            return entry

        self.firstname_entry = field(1, "Vezetéknév")
        self.lastname_entry = field(2, "Keresztnév")
        self.username_entry = field(3, "Felhasználónév")
        self.email_entry = field(4, "Email")
        self.password_entry = field(5, "Jelszó", show="*")
        self.confirm_entry = field(6, "Jelszó újra", show="*")

        ctk.CTkButton(self.glass, text="Regisztráció", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=self.register).grid(row=7, column=0, padx=50, pady=(10,5), sticky="ew")

        ctk.CTkButton(self.glass, text="Vissza a bejelentkezéshez", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=lambda: self.app.show_frame(LoginView)).grid(row=8, column=0, padx=50, pady=(5,20), sticky="ew")

        self.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        if hasattr(self, "resize_after_id"):
            self.after_cancel(self.resize_after_id)
        self.resize_after_id = self.after(60, lambda: self._layout(event.width, event.height))

    def _layout(self, width, height):
        if width > 0 and height > 0:
            self.bg_image.configure(size=(width, height))
            pad_x = max(int(width * 0.22), 260)
            pad_y = max(int(height * 0.18), 140)
            self.glass.grid_configure(padx=pad_x, pady=pad_y)

    def register(self):
        lastname = self.lastname_entry.get().strip()
        firstname = self.firstname_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        confirm = self.confirm_entry.get().strip()

        regex = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"

        if not all([firstname, lastname, username, email, password, confirm]):
            messagebox.showwarning("Hiányzó adat", "Kérlek töltsd ki az összes mezőt.")
            return

        if not re.fullmatch(regex, email):
            messagebox.showwarning("Érvénytelen", "Nem érvényes email cím!")
            return

        if not is_password_strong(password):
            messagebox.showwarning(
                "Gyenge jelszó",
                "A jelszónak legalább 8 karakter hosszúnak kell lennie, \brés tartalmaznia kell kis- és nagybetűt, valamint egy speciális karaktert."
            )
            return

        if password != confirm:
            messagebox.showerror("Hiba", "A jelszavak nem egyeznek.")
            return

        result = self.controller.register(lastname, firstname, username, email, password)
        if result:
            self.app.show_frame(LoginView)
