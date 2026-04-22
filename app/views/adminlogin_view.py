# AdminLoginView rewritten with light glassmorphism (matching LoginView)

import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter
from app.model.admin_model import AdminModel

class AdminLoginView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None):
        super().__init__(master, fg_color="transparent")
        self.app = app_reference
        self.admin_model = AdminModel()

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

        self.glass = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=20, border_width=1, border_color="#DDE6EE",)
        self.glass.grid(row=0, column=0, sticky="nsew", padx=260, pady=140)
        self.glass.grid_rowconfigure(list(range(0, 10)), weight=1)
        self.glass.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.glass, fg_color="#E8EEF3", corner_radius=14, border_width=1, border_color="#DDE6EE")
        header.grid(row=0, column=0, padx=40, pady=(25, 10), sticky="ew")

        ctk.CTkLabel(header, text="Admin bejelentkezés", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1e1e1e").pack(pady=12)

        def field(row, placeholder, **kwargs):
            entry = ctk.CTkEntry(self.glass, placeholder_text=placeholder, height=38, corner_radius=10, border_color="#DDE6EE",**kwargs)
            entry.grid(row=row, column=0, padx=50, pady=4, sticky="ew")
            return entry

        self.username_entry = field(1, "Felhasználónév")
        self.password_entry = field(2, "Jelszó", show="*")
        self.admin_code_entry = field(3, "Admin azonosító", show="*")

        ctk.CTkButton(self.glass,text="Bejelentkezés", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=self.login_admin,).grid(row=4, column=0, padx=50, pady=(10, 5), sticky="ew")

        ctk.CTkButton(self.glass, text="Vissza a felhasználói bejelentkezéshez", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=self.go_back,).grid(row=5, column=0, padx=50, pady=(5, 10), sticky="ew")

        ctk.CTkButton(self.glass, text="Kilépés", height=40, fg_color="#d9534f", hover_color="#c9302c", corner_radius=10, text_color="white", command=self.quit_app,).grid(row=6, column=0, padx=50, pady=(5, 20), sticky="ew")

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

    def login_admin(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        admin_code = self.admin_code_entry.get().strip()

        if not username or not password or not admin_code:
            messagebox.showwarning("Hiányzó adatok", "Kérlek, töltsd ki az összes mezőt!")
            return

        admin = self.admin_model.authenticate_admin(username, password, admin_code)
        if admin:
            from app.views.admin_dashboard_view import AdminDashboardView
            self.app.show_frame(AdminDashboardView, admin=admin)
        else:
            messagebox.showerror("Hiba", "Hibás bejelentkezési adatok!")

    def go_back(self):
        from app.views.login_view import LoginView
        self.app.show_frame(LoginView)

    def quit_app(self):
        if messagebox.askyesno("Kilépés", "Biztosan ki akarsz lépni?"):
            self.app.destroy()
