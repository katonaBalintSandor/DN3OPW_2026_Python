import os
import customtkinter as ctk
from PIL import Image, ImageEnhance, ImageFilter
from app.model.event_model import EventModel


class EventView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user
        self.event_model = EventModel()

        self.current_page = 1
        self.events_per_page = ctk.IntVar(value=10)

        self.all_events = []
        self.filtered_events = []

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(9))
        dark = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(dark, size=(1920, 1080))

        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D0D7DE",)
        self.panel.grid(row=0, column=0, padx=220, pady=120, sticky="nsew")
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self.panel, fg_color="#E8EEF3", corner_radius=20)
        header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Könyvtári események", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1A1A1A",).grid(row=0, column=0, padx=20, sticky="w")

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=140, height=40, corner_radius=12, command=self.go_back,).grid(row=0, column=1, padx=15)

        search_frame = ctk.CTkFrame(self.panel, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", pady=(5, 5))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Keresés esemény név vagy könyvtár alapján...", height=40, corner_radius=12, border_color="#DDE6EE")
        self.search_entry.grid(row=0, column=0, padx=30, sticky="ew")

        ctk.CTkButton(search_frame, text="Keresés", fg_color="#5A8DF0", hover_color="#4476D6", width=120, height=40, corner_radius=12, command=self.filter_events).grid(row=0, column=1, padx=20)

        self.search_entry.bind("<KeyRelease>", self.filter_events)

        self.scroll = ctk.CTkScrollableFrame(self.panel, fg_color="#EDF2F7", corner_radius=18, border_width=1, border_color="#DDE6EE", height=350)
        self.scroll.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
        self.scroll.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(self.panel, fg_color="transparent")
        pagination.grid(row=4, column=0, pady=(0, 20), sticky="ew")
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Elemek:", font=ctk.CTkFont(size=14), text_color="#1A1A1A",).grid(row=0, column=0, padx=(20, 5))

        ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], fg_color="#5A8DF0", button_color="#4476D6", variable=self.events_per_page, command=lambda _: self.render_page()).grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", width=100, fg_color="#5A8DF0", hover_color="#4476D6", corner_radius=12, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A",)
        self.page_label.grid(row=0, column=3, padx=10)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", width=120, fg_color="#5A8DF0", hover_color="#4476D6", corner_radius=12, command=self.next_page)
        self.next_btn.grid(row=0, column=4, padx=5)

        self.load_events()

    def go_back(self):
        from app.views.home_view import HomeView

        self.app.show_frame(HomeView, user=self.user)

    def load_events(self):
        self.all_events = self.event_model.get_all_events()
        self.filtered_events = list(self.all_events)
        self.current_page = 1
        self.render_page()

    def filter_events(self, event=None):
        query = self.search_entry.get().lower().strip()

        if not query:
            self.filtered_events = list(self.all_events)
        else:
            self.filtered_events = [
                e
                for e in self.all_events
                if query in e["title"].lower()
                or query in e["header"].lower()
                or query in e["library_name"].lower()
            ]

        self.current_page = 1
        self.render_page()

    def render_page(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        limit = int(self.events_per_page.get())
        total = len(self.filtered_events)

        pages = max(1, (total + limit - 1) // limit)
        self.page_label.configure(text=f"{self.current_page} / {pages}")

        start = (self.current_page - 1) * limit
        end = start + limit
        page_items = self.filtered_events[start:end]

        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        for i, event in enumerate(page_items):
            self.create_event_card(event, i)

    def next_page(self):
        self.current_page += 1
        self.render_page()

    def prev_page(self):
        self.current_page -= 1
        self.render_page()

    def create_event_card(self, event, index):
        card = ctk.CTkFrame(self.scroll, fg_color="#E7ECF2", corner_radius=16, border_width=1, border_color="#D0D7DE",)
        card.grid(row=index, column=0, padx=15, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        img_path = f"assets/images/events/{event['picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/event.png"

        img = Image.open(img_path).resize((100, 140))
        ctk_img = ctk.CTkImage(light_image=img, size=(100, 140))

        ctk.CTkLabel(card, text="", image=ctk_img).grid(row=0, column=0, padx=15, pady=15)

        info = (
            f"{event['title']}\n"
            f"{event['header']}\n"
            f"{event['date']}\n"
            f"{event['library_name']}"
        )

        ctk.CTkLabel(card, text=info, justify="left", font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A",).grid(row=0, column=1, padx=10, sticky="w")

        ctk.CTkButton(card, text="Részletek", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=12, command=lambda e=event: self.open_event_details(e),).grid(row=0, column=2, padx=15, pady=10)

    def open_event_details(self, event):
        from app.views.event_details_view import EventDetailsView

        self.app.show_frame(EventDetailsView, user=self.user, event=event)
