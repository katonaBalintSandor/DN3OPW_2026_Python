import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter
from app.model.book_model import BookModel
from app.model.topic_model import TopicModel


class AddTopicView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user

        self.book_model = BookModel()
        self.topic_model = TopicModel()

        self.books = self.book_model.get_all_books()

        self.selected_book_id = None

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(7))
        darkened = ImageEnhance.Brightness(blurred).enhance(0.42)
        self.bg_image = ctk.CTkImage(darkened, size=(1920, 1080))

        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#DDE6EE")
        panel.grid(row=0, column=0, padx=260, pady=120, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(panel, fg_color="#E8EEF3", corner_radius=20)
        header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

        ctk.CTkLabel(header, text="Új téma hozzáadása", font=ctk.CTkFont(size=28, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, padx=20, pady=15, sticky="w")

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=12, command=self.go_back).grid(row=0, column=1, padx=15)

        form = ctk.CTkFrame(panel, fg_color="transparent")
        form.grid(row=1, column=0, padx=40, pady=10, sticky="nsew")
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(form, text="Válassz ki egy könyvet:", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, sticky="w")

        self.book_select = ctk.CTkOptionMenu(form, values=[f"{b['title']} – {b['author']}" for b in self.books], fg_color="#5A8DF0", button_color="#4476D6", width=350, command=self.select_book)
        self.book_select.grid(row=1, column=0, pady=5, sticky="w")

        ctk.CTkLabel(form, text="Téma címe:", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1A1A1A").grid(row=2, column=0, pady=(15, 0), sticky="w")

        self.topic_entry = ctk.CTkEntry(form, placeholder_text="Pl. Mit gondoltok a karakterek fejlődéséről?", height=40, corner_radius=12, border_color="#DDE6EE")
        self.topic_entry.grid(row=3, column=0, sticky="ew")

        ctk.CTkLabel(form, text="Véleményed:", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1A1A1A").grid(row=4, column=0, pady=(15, 0), sticky="w")

        self.desc_text = ctk.CTkTextbox(form, height=180, corner_radius=12, border_color="#DDE6EE",)
        self.desc_text.grid(row=5, column=0, sticky="ew")

        ctk.CTkLabel(form, text="Értékelés (1–5):", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1A1A1A").grid(row=6, column=0, pady=(15, 0), sticky="w")

        self.rating_select = ctk.CTkOptionMenu(form, values=["1", "2", "3", "4", "5"], fg_color="#5A8DF0", button_color="#4476D6", width=130)
        self.rating_select.set("5")
        self.rating_select.grid(row=7, column=0, sticky="w")

        ctk.CTkButton(panel, text="Téma létrehozása", fg_color="#5A8DF0", hover_color="#4476D6", corner_radius=14, height=45, width=200, command=self.save_topic).grid(row=2, column=0, pady=20)

    def select_book(self, value):
        idx = self.book_select.get()
        index = self.book_select._values.index(idx)
        self.selected_book_id = self.books[index]["id"]

    def save_topic(self):
        if not self.selected_book_id:
            messagebox.showerror("Hiba", "Válassz könyvet!")
            return

        topic = self.topic_entry.get().strip()
        desc = self.desc_text.get("1.0", "end").strip()
        rating = int(self.rating_select.get())

        if not topic or not desc:
            messagebox.showerror("Hiba", "Minden mező kitöltése kötelező!")
            return

        ok = self.topic_model.add_topic(topic=topic, description=desc, rating=rating, book_id=self.selected_book_id, user_id=self.user["id"])

        if ok:
            messagebox.showinfo("Siker", "A téma sikeresen létrehozva!")
            self.go_back()

    def go_back(self):
        from app.views.community_view import CommunityView
        self.app.show_frame(CommunityView, user=self.user)
