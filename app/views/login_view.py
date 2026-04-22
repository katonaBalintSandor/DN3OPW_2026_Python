import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter
from app.controllers.auth_controller import AuthController
from app.views.home_view import HomeView

class LoginView(ctk.CTkFrame):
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
        self.glass.grid(row=0, column=0, sticky="nsew", padx=260, pady=160)
        self.glass.grid_rowconfigure((0,1,2,3,4,5,6), weight=1)
        self.glass.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.glass, fg_color="#E8EEF3", corner_radius=14, border_width=1, border_color="#DDE6EE")
        header.grid(row=0, column=0, padx=30, pady=(25,10), sticky="ew")

        ctk.CTkLabel(header, text="Könyvtárkereső bejelentkezés", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1e1e1e").pack(pady=12)

        self.username_entry = ctk.CTkEntry(self.glass, placeholder_text="Felhasználónév", height=38, corner_radius=10,border_color="#DDE6EE")
        self.username_entry.grid(row=1, column=0, padx=40, sticky="ew")

        self.password_entry = ctk.CTkEntry(self.glass, placeholder_text="Jelszó", show="*", height=38, corner_radius=10, border_color="#DDE6EE")
        self.password_entry.grid(row=2, column=0, padx=40, pady=10, sticky="ew")

        ctk.CTkButton(self.glass, text="Bejelentkezés", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=self.login).grid(row=3, column=0, padx=40, sticky="ew")

        ctk.CTkButton(self.glass, text="Admin bejelentkezés", height=40, fg_color="#5a89e8", hover_color="#4575d4", corner_radius=10, text_color="white", command=self.open_admin_login).grid(row=4, column=0, padx=40, pady=10, sticky="ew")

        ctk.CTkButton(self.glass, text="Regisztráció", height=40, fg_color="#5a89e8", hover_color="#4575d4" , corner_radius=10, text_color="white", command=self.open_register).grid(row=5, column=0, padx=40, sticky="ew")

        ctk.CTkButton(self.glass, text="Kilépés", height=40, fg_color="#d9534f", hover_color="#c9302c", corner_radius=10, text_color="white", command=self.quit).grid(row=6, column=0, padx=40, pady=(0,25), sticky="ew")

        self.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        if hasattr(self, "resize_after_id"):
            self.after_cancel(self.resize_after_id)
        self.resize_after_id = self.after(60, lambda: self._layout(event.width, event.height))

    def _layout(self, width, height):
        if width <= 0 or height <= 0:
            return
        self.bg_image.configure(size=(width, height))

        pad_x = max(int(width * 0.22), 260)
        pad_y = max(int(height * 0.15), 160)
        self.glass.grid_configure(padx=pad_x, pady=pad_y)

    def open_admin_login(self):
        from app.views.adminlogin_view import AdminLoginView
        self.app.show_frame(AdminLoginView)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Hiányzó adatok", "Kérlek, töltsd ki az összes mezőt!")
            return

        user = self.controller.authenticate(username, password)
        if user:
            self.app.show_frame(HomeView, user=user)
        else:
            messagebox.showerror("Hiba", "Hibás felhasználónév vagy jelszó!")

    def open_register(self):
        from app.views.register_view import RegisterView
        self.app.show_frame(RegisterView)

    def quit(self):
        if messagebox.askyesno("Kilépés", "Biztosan ki akarsz lépni?"):
            self.app.destroy()
