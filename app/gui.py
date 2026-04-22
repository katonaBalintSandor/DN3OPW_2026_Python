# app/gui.py
import customtkinter as ctk
from app.views.login_view import LoginView

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Könyvtár kereső")
        self.geometry("1920x1080")
        self.minsize(1920, 1080)
        self.maxsize(2560, 1440)
        self.resizable(True, True)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.center_window(1920, 1080)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")

        self.current_frame = None
        self.show_frame(LoginView)

    def show_frame(self, frame_class, **kwargs):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = frame_class(self, app_reference=self, **kwargs)
        self.current_frame.grid(row=0, column=0, sticky="nsew")

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width / 2) - (width / 2))
        y = int((screen_height / 2) - (height / 2))
        self.geometry(f"{width}x{height}+{x}+{y}")

