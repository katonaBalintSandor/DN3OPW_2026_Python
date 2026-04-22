import os
import customtkinter as ctk
from PIL import Image, ImageEnhance, ImageFilter


class EventDetailsView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None, event=None, from_admin=False):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user
        self.event = event
        self.from_admin = from_admin

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(9))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(dark_bg, size=(1920, 1080))
        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D9D9D9",)
        self.panel.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.65, relheight=0.85)
        self.panel.grid_columnconfigure(1, weight=1)
        self.panel.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self.panel, fg_color="#E8EEF3", corner_radius=15)
        header.grid(row=0, column=0, columnspan=2,sticky="ew", padx=20, pady=(15, 5))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Esemény részletei", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1A1A1A",).grid(row=0, column=0, sticky="w", padx=20, pady=10)

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=140, corner_radius=10, command=self.go_back).grid(row=0, column=1, padx=20)

        img_path = f"assets/images/events/{event['picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/event.png"

        img = Image.open(img_path).resize((260, 260))
        self.event_img = ctk.CTkImage(img, size=(260, 260))

        ctk.CTkLabel(self.panel, text="", image=self.event_img).grid(row=1, column=0, padx=20, pady=10, sticky="n")

        right_panel = ctk.CTkFrame(self.panel, fg_color="transparent")
        right_panel.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(right_panel, text=f"Cím: {event['header']}", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1A1A1A", anchor="w", justify="left").grid(row=0, column=0, sticky="w", pady=(10, 5))

        ctk.CTkLabel(right_panel, text=f"Alcím: {event['header']}", font=ctk.CTkFont(size=18), text_color="#333", anchor="w", justify="left").grid(row=1, column=0, sticky="w", pady=5)

        ctk.CTkLabel(right_panel, text=f"Dátum: {event['date']}", font=ctk.CTkFont(size=18), text_color="#222", anchor="w").grid(row=2, column=0, sticky="w", pady=5)

        if "library_name" in event:
            ctk.CTkLabel(right_panel, text=f"Könyvtár: {event['library_name']}", font=ctk.CTkFont(size=18), text_color="#222", anchor="w").grid(row=3, column=0, sticky="w", pady=5)

        desc_box = ctk.CTkScrollableFrame(right_panel, fg_color="#EDF2F7", corner_radius=12, border_width=1, border_color="#DDE6EE", height=200)
        desc_box.grid(row=5, column=0, pady=10, sticky="nsew")
        desc_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(desc_box, text=event["description"], font=ctk.CTkFont(size=15), text_color="#1A1A1A", justify="left", wraplength=500, anchor="nw").grid(row=0, column=0, sticky="nw", padx=10, pady=10)

    def go_back(self):
        if self.from_admin:
            from app.views.admin_event_view import AdminEventView
            self.app.show_frame(AdminEventView, admin=self.user)
        else:
            from app.views.event_view import EventView
            self.app.show_frame(EventView, user=self.user)
