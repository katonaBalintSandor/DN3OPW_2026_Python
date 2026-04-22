import os
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image, ImageEnhance, ImageFilter

from app.model.topic_model import TopicModel
from app.model.book_model import BookModel


class CommunityView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user

        self.topic_model = TopicModel()
        self.book_model = BookModel()

        self.current_page = 1
        self.items_per_page = ctk.IntVar(value=10)

        self.all_topics = []
        self.filtered_topics = []

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(7))
        dark = ImageEnhance.Brightness(blurred).enhance(0.40)
        self.bg_image = ctk.CTkImage(dark, size=(1920, 1080))
        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D9D9D9")
        self.panel.grid(row=0, column=0, padx=200, pady=80, sticky="nsew")
        self.panel.grid_columnconfigure(0, weight=1)
        self.panel.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self.panel, fg_color="#E8EEF3", corner_radius=20)
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Közösség – Könyv vélemények", font=ctk.CTkFont(size=30, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, sticky="w", padx=20, pady=10)

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=150, corner_radius=12, command=self.go_back).grid(row=0, column=1, padx=20)

        search_frame = ctk.CTkFrame(self.panel, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", pady=(5, 5))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Keresés téma vagy könyv alapján...",height=40, corner_radius=12, border_color="#DDE6EE")
        self.search_entry.grid(row=0, column=0, padx=30, sticky="ew")

        ctk.CTkButton(search_frame, text="Keresés", fg_color="#5A8DF0", hover_color="#4476D6", width=120, height=40, corner_radius=12, command=self.search_topics).grid(row=0, column=1, padx=20)

        self.topic_list = ctk.CTkScrollableFrame(self.panel, fg_color="#EDF2F7", corner_radius=18, border_width=1, border_color="#DDE6EE")
        self.topic_list.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        self.topic_list.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(self.panel, fg_color="transparent")
        pagination.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 10))
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Megjelenített témák:", text_color="#1A1A1A", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=10, sticky="w")

        ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], variable=self.items_per_page, command=lambda _: self.render_page()).grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", width=120, corner_radius=10, fg_color="#5A8DF0", hover_color="#4476D6", command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", width=130, corner_radius=10, fg_color="#5A8DF0", hover_color="#4476D6", command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", text_color="#1A1A1A", font=ctk.CTkFont(size=15, weight="bold"))
        self.page_label.grid(row=0, column=4, padx=10)

        ctk.CTkButton(self.panel, text="Új téma létrehozása", fg_color="#5A8DF0", hover_color="#4476D6", width=250, height=45, corner_radius=15, font=ctk.CTkFont(size=16, weight="bold"), command=self.open_add_topic).grid(row=5, column=0, pady=(5, 20))

        self.load_topics()

    def go_back(self):
        from app.views.home_view import HomeView
        self.app.show_frame(HomeView, user=self.user)

    def open_add_topic(self):
        from app.views.add_topic_view import AddTopicView
        self.app.show_frame(AddTopicView, user=self.user)

    def load_topics(self):
        self.all_topics = self.topic_model.get_all_topics()
        self.filtered_topics = list(self.all_topics)
        self.current_page = 1
        self.render_page()

    def search_topics(self):
        query = self.search_entry.get().lower().strip()
        if not query:
            self.filtered_topics = list(self.all_topics)
        else:
            self.filtered_topics = [
                t for t in self.all_topics
                if query in t["topic"].lower() or query in t["book_title"].lower()
            ]

        self.current_page = 1
        self.render_page()

    def next_page(self):
        self.current_page += 1
        self.render_page()

    def prev_page(self):
        self.current_page -= 1
        self.render_page()

    def render_page(self):
        for w in self.topic_list.winfo_children():
            w.destroy()

        limit = int(self.items_per_page.get())
        total = len(self.filtered_topics)
        pages = max(1, (total + limit - 1) // limit)

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * limit
        end = start + limit

        for i, topic in enumerate(self.filtered_topics[start:end]):
            self.create_topic_card(topic, i)

    def create_topic_card(self, topic, index):
        card = ctk.CTkFrame(self.topic_list, fg_color="#E7ECF2", corner_radius=16, border_width=1, border_color="#D0D7DE")
        card.grid(row=index, column=0, padx=15, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        img_path = f"assets/images/books/{topic['book_picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/book.png"

        img = Image.open(img_path).resize((90, 120))
        tk_img = ctk.CTkImage(img, size=(90, 120))

        ctk.CTkLabel(card, text="", image=tk_img).grid(row=0, column=0, padx=10, pady=10)

        info = (
            f"{topic['book_title']}    {topic['rating']}/5\n"
            f"{topic['user_firstname']} {topic['user_lastname']}\n\n"
            f"{topic['topic']}"
        )

        ctk.CTkLabel(card, text=info, font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A", justify="left", anchor="w").grid(row=0, column=1, sticky="w", padx=10)

        ctk.CTkButton(card, text="Megnyitás", fg_color="#5A8DF0", hover_color="#4476D6", corner_radius=15, width=150, command=lambda tid=topic["id"]: self.open_topic(tid)).grid(row=0, column=2, padx=15, pady=10)

    def open_topic(self, topic_id):
        from app.views.topic_details_view import TopicDetailsView

        topic = self.topic_model.get_topic_by_id(topic_id)

        if not topic:
            messagebox.showerror("Hiba", "A témát nem sikerült betölteni!")
            return

        self.app.show_frame(TopicDetailsView, user=self.user, topic=topic)

