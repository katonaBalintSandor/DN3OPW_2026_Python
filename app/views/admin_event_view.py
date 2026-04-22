import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter

from app.model.event_model import EventModel


class AdminEventView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, admin=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.admin = admin
        self.event_model = EventModel()

        self.current_page = 1
        self.events_per_page = ctk.StringVar(value="10")

        self.all_events = []
        self.filtered_events = []
        self.filter_my_events = False

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(9))
        dark = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(dark, size=(1920, 1080))
        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D9D9D9")
        self.panel.grid(row=0, column=0, padx=200, pady=80, sticky="nsew")
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self.panel, fg_color="#E8EEF3", corner_radius=20)
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Események kezelése", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, sticky="w", padx=20, pady=10)

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=140, corner_radius=10, command=self.go_back).grid(row=0, column=1, padx=20)

        action_bar = ctk.CTkFrame(self.panel, fg_color="#F2F2F2")
        action_bar.grid(row=1, column=0, sticky="ew", padx=20)

        ctk.CTkButton(action_bar, text="Esemény hozzáadása", fg_color="#5A8DF0", hover_color="#4476D6", width=220, height=40, corner_radius=10, command=self.open_add_event).grid(row=0, column=0, padx=10, pady=(0, 10))

        self.own_checkbox = ctk.CTkCheckBox(action_bar, text="Csak az általam létrehozottak", text_color="#1A1A1A", command=self.toggle_filter)
        self.own_checkbox.grid(row=0, column=1, padx=10, pady=(0, 10))

        action_bar.grid_columnconfigure(2, weight=1)

        self.event_list = ctk.CTkScrollableFrame(self.panel, fg_color="#EDF2F7", corner_radius=18, border_width=1, border_color="#DDE6EE")
        self.event_list.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        self.event_list.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(self.panel, fg_color="#E8EEF3", corner_radius=15)
        pagination.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Megjelenített események:", font=ctk.CTkFont(size=14), text_color="#1A1A1A").grid(row=0, column=0, padx=15)

        ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], variable=self.events_per_page, fg_color="#5A8DF0", button_color="#4476D6", command=lambda _: self.reset_and_render()).grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", fg_color="#5A8DF0", hover_color="#4476D6", width=120, corner_radius=10, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=10, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", font=ctk.CTkFont(size=14, weight="bold"), text_color="#1A1A1A")
        self.page_label.grid(row=0, column=4, padx=10)

        self.load_events()
        self.bind("<Configure>", self.on_resize)

    def go_back(self):
        from app.views.admin_dashboard_view import AdminDashboardView
        self.app.show_frame(AdminDashboardView, admin=self.admin)

    def load_events(self):
        self.all_events = self.event_model.get_all_events()
        self.apply_filter()

    def apply_filter(self):
        if self.filter_my_events:
            self.filtered_events = [
                event for event in self.all_events
                if event["admin_id"] == self.admin["id"]
            ]
        else:
            self.filtered_events = self.all_events.copy()

        self.current_page = 1
        self.render_page()

    def toggle_filter(self):
        self.filter_my_events = bool(self.own_checkbox.get())
        self.apply_filter()

    def reset_and_render(self):
        self.current_page = 1
        self.render_page()

    def render_page(self):
        for widget in self.event_list.winfo_children():
            widget.destroy()

        limit = int(self.events_per_page.get())
        total = len(self.filtered_events)
        pages = max(1, (total + limit - 1) // limit)

        if self.current_page > pages:
            self.current_page = pages
        if self.current_page < 1:
            self.current_page = 1

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * limit
        end = start + limit
        page_items = self.filtered_events[start:end]

        if not page_items:
            ctk.CTkLabel(self.event_list, text="Nincs megjeleníthető esemény.", font=ctk.CTkFont(size=16, weight="bold"), text_color="#555555").grid(row=0, column=0, pady=20)
            return

        for index, event in enumerate(page_items):
            self.create_event_card(event, index)

    def next_page(self):
        limit = int(self.events_per_page.get())
        total = len(self.filtered_events)
        pages = max(1, (total + limit - 1) // limit)

        if self.current_page < pages:
            self.current_page += 1
            self.render_page()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.render_page()

    def create_event_card(self, event, index):
        card = ctk.CTkFrame(self.event_list, fg_color="#E7ECF2", corner_radius=16, border_width=1, border_color="#D0D7DE")
        card.grid(row=index, column=0, padx=15, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        img_path = (
            f"assets/images/events/{event['picture']}"
            if event.get("picture") else "assets/images/placeholders/event.png"
        )
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/event.png"

        img = Image.open(img_path).resize((100, 100))
        tk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(100, 100))

        img_label = ctk.CTkLabel(card, text="", image=tk_img)
        img_label.image = tk_img
        img_label.grid(row=0, column=0, padx=10, pady=10)

        text = (
            f"{event['title']}\n"
            f"{event['header']}\n"
            f"{event['date']}\n"
            f"Könyvtár: {event.get('library_name', 'Ismeretlen')}\n"
            f"Létrehozta: {event.get('admin_username', 'Ismeretlen')}"
        )

        ctk.CTkLabel(card, text=text, font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A", anchor="w", justify="left").grid(row=0, column=1, padx=10, sticky="w")

        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=15, pady=10, sticky="e")

        ctk.CTkButton(btn_frame, text="Megnyitás", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=10,command=lambda e=event: self.open_event(e)).grid(row=0, column=0, padx=5, pady=5)

        if event["admin_id"] == self.admin["id"]:
            ctk.CTkButton(btn_frame, text="Módosítás", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=10, command=lambda e=event: self.open_edit_event(e)).grid(row=1, column=0, padx=5, pady=5)

            ctk.CTkButton(btn_frame, text="Törlés", fg_color="#E25C5C", hover_color="#C94A4A", width=130, corner_radius=10, command=lambda e=event: self.delete_event(e)).grid(row=2, column=0, padx=5, pady=5)

    def open_event(self, event):
        from app.views.event_details_view import EventDetailsView
        self.app.show_frame(EventDetailsView, user=self.admin, event=event, from_admin=True)

    def delete_event(self, event):
        if not messagebox.askyesno("Törlés megerősítése",f"Biztosan törölni szeretnéd az eseményt?\n\n{event['title']}"):
            return

        ok = self.event_model.delete_event(event["id"])

        if ok:
            messagebox.showinfo("Siker", "Az esemény törölve!")
            self.load_events()
        else:
            messagebox.showerror("Hiba", "Nem sikerült törölni az eseményt!")

    def open_edit_event(self, event):
        from app.views.edit_event_view import EditEventView
        self.app.show_frame(EditEventView, admin=self.admin, event=event)

    def open_add_event(self):
        from app.views.add_event_view import AddEventView
        self.app.show_frame(AddEventView, admin=self.admin)

    def on_resize(self, event):
        if event.width > 0 and event.height > 0:
            self.bg_image.configure(size=(event.width, event.height))