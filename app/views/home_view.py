import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter
from app.model.library_model import LibraryModel
from app.model.book_model import BookModel
from app.views.profile_view import ProfileView


class HomeView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user
        self.library_model = LibraryModel()
        self.book_model = BookModel()

        self.library_page = 1
        self.library_limit = 10
        self.library_data = []

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg.filter(ImageFilter.GaussianBlur(6))
        dark = ImageEnhance.Brightness(blurred).enhance(0.45)
        self.bg_image = ctk.CTkImage(light_image=dark, size=(1920, 1080))

        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.glass = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#DDE6EE")
        self.glass.grid(row=0, column=0, padx=220, pady=120, sticky="nsew")

        self.glass.grid_rowconfigure(3, weight=1)
        self.glass.grid_rowconfigure(6, weight=3)
        self.glass.grid_columnconfigure(0, weight=1)

        self.header = ctk.CTkFrame(self.glass, fg_color="#E8EEF3", corner_radius=20, border_width=1, border_color="#DDE6EE")
        self.header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

        for col in range(5):
            self.header.grid_columnconfigure(col, weight=0)
        self.header.grid_columnconfigure(0, weight=1)

        name = f"{self.user['firstname']} {self.user['lastname']}"

        ctk.CTkLabel(self.header, text=f"Üdvözöllek, {name}!", font=ctk.CTkFont(size=32, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, padx=20, sticky="w")

        buttons = [
            ("Profilom", self.open_profile),
            ("Közösség", self.open_community),
            ("Események", self.open_event),
            ("Kijelentkezés", self.logout)
        ]

        for i, (label, cmd) in enumerate(buttons, start=1):
            ctk.CTkButton( self.header, text=label, fg_color="#5A8DF0" if label != "Kijelentkezés" else "#E25C5C", hover_color="#4476D6" if label != "Kijelentkezés" else "#C94A4A", width=130, height=40, corner_radius=10, command=cmd).grid(row=0, column=i, padx=5, pady=10)

        search_frame = ctk.CTkFrame(self.glass, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", pady=(5, 5))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Keresés könyvtár név vagy város alapján...", height=40, corner_radius=12, border_color="#DDE6EE",)
        self.search_entry.grid(row=0, column=0, padx=30, sticky="ew")

        ctk.CTkButton(search_frame, text="Keresés", fg_color="#5A8DF0", hover_color="#4476D6", width=120, height=40, corner_radius=12, command=self.search_libraries).grid(row=0, column=1, padx=20)

        self.library_list = ctk.CTkScrollableFrame(self.glass, fg_color="#EDF2F7", corner_radius=18, border_width=1, border_color="#DDE6EE", height=350)
        self.library_list.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        self.library_list.grid_columnconfigure(0, weight=1)

        pagination_frame = ctk.CTkFrame(self.glass, fg_color="transparent")
        pagination_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 10))
        pagination_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination_frame, text="Találatok száma:", text_color="#1A1A1A", font=ctk.CTkFont(size=14)).grid(row=0, column=0, sticky="w")

        self.limit_select = ctk.CTkOptionMenu(pagination_frame, values=["10", "15", "20"], command=self.change_limit)
        self.limit_select.set("10")
        self.limit_select.grid(row=0, column=1, padx=10, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination_frame, text="Előző", width=90, fg_color="#5A8DF0", hover_color="#4476D6", command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=10)

        self.page_label = ctk.CTkLabel(pagination_frame, text="1. oldal", text_color="#1A1A1A", font=ctk.CTkFont(size=15, weight="bold"))
        self.page_label.grid(row=0, column=3, padx=10)

        self.next_btn = ctk.CTkButton(pagination_frame, text="Következő", width=120, fg_color="#5A8DF0", hover_color="#4476D6", command=self.next_page)
        self.next_btn.grid(row=0, column=4, padx=10)

        ctk.CTkLabel(self.glass, text="Ajánlott könyvek neked", font=ctk.CTkFont(size=22, weight="bold"), text_color="#1A1A1A").grid(row=5, column=0, sticky="w", padx=30)

        self.recommend_list = ctk.CTkScrollableFrame(self.glass, fg_color="#EDF2F7", corner_radius=18, border_width=1, border_color="#DDE6EE", height=550)
        self.recommend_list.grid(row=6, column=0, padx=20, pady=10, sticky="nsew")
        self.recommend_list.grid_columnconfigure(0, weight=1)

        self.load_libraries()
        self.load_recommendations()

        self.bind("<Configure>", self.on_resize)

    def change_limit(self, limit):
        self.library_limit = int(limit)
        self.library_page = 1
        self.load_libraries()

    def next_page(self):
        total = len(self.library_data)
        max_page = max(1, (total + self.library_limit - 1) // self.library_limit)
        if self.library_page < max_page:
            self.library_page += 1
            self.load_libraries()

    def prev_page(self):
        if self.library_page > 1:
            self.library_page -= 1
            self.load_libraries()

    def load_libraries(self, override=None):
        for w in self.library_list.winfo_children():
            w.destroy()

        if override is not None:
            self.library_data = override
        else:
            self.library_data = self.library_model.get_all_libraries()

        if not self.library_data:
            ctk.CTkLabel(self.library_list, text="Nincs elérhető könyvtár.", font=ctk.CTkFont(size=18, weight="bold"), text_color="#555").grid(row=0, column=0, pady=25)
            return

        total = len(self.library_data)
        start = (self.library_page - 1) * self.library_limit
        end = start + self.library_limit
        page_items = self.library_data[start:end]

        max_page = max(1, (total + self.library_limit - 1) // self.library_limit)
        self.page_label.configure(text=f"{self.library_page}. oldal / {max_page}")

        self.prev_btn.configure(state="disabled" if self.library_page == 1 else "normal")
        self.next_btn.configure(state="disabled" if self.library_page >= max_page else "normal")

        for i, lib in enumerate(page_items):
            self.create_library_card(lib, i)

    def create_library_card(self, lib, index):
        total = self.book_model.sum_books_in_library(lib["id"])

        card = ctk.CTkFrame(self.library_list, fg_color="#E7ECF2", corner_radius=16, border_width=1, border_color="#D0D7DE")
        card.grid(row=index, column=0, padx=15, pady=10, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text=f"{lib['name']} ({lib['city']}) —  Összes könyv: {total}", font=ctk.CTkFont(size=18, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, sticky="w", padx=15, pady=10)

        ctk.CTkButton(card, text="Megtekintés", fg_color="#5A8DF0", hover_color="#4476D6", width=140, height=40, corner_radius=12, command=lambda library_id=lib["id"]: self.open_library(library_id)).grid(row=0, column=1, padx=15, pady=10)

    def search_libraries(self):
        query = self.search_entry.get().strip().lower()
        all_libs = self.library_model.get_all_libraries()

        if not query:
            self.library_page = 1
            self.load_libraries(all_libs)
            return

        filtered = [
            lib for lib in all_libs
            if query in lib["name"].lower() or query in lib["city"].lower()
        ]

        self.library_page = 1
        self.load_libraries(filtered)

    def load_recommendations(self):
        for w in self.recommend_list.winfo_children():
            w.destroy()

        recs = self.book_model.get_recommendations_for_user(self.user["id"], limit=6)

        if not recs:
            ctk.CTkLabel(self.recommend_list, text="Nincsenek ajánlott könyvek", font=ctk.CTkFont(size=16, weight="bold"), text_color="#555").grid(row=0, column=0, pady=20)
            return

        for i, b in enumerate(recs):
            self.create_recommend_card(b, i)

    def create_recommend_card(self, book, index):
        card = ctk.CTkFrame(self.recommend_list, fg_color="#E7ECF2", corner_radius=16, border_width=1, border_color="#D0D7DE")
        card.grid(row=index, column=0, padx=15, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        img_path = f"assets/images/books/{book['picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/book.png"

        img = Image.open(img_path).resize((90, 125))
        tk_img = ctk.CTkImage(light_image=img, size=(90, 125))

        image_label = ctk.CTkLabel(card, text="", image=tk_img)
        image_label.image = tk_img
        image_label.grid(row=0, column=0, padx=15, pady=15)

        text = (
            f"{book['title']} — {book['author']}\n"
            f"Kategória: {book['category']}\n"
            f"Készlet: {book['quantity']}"
        )

        ctk.CTkLabel(card, text=text, font=ctk.CTkFont(size=15, weight="bold"), justify="left", anchor="w", text_color="#1A1A1A").grid(row=0, column=1, sticky="w", padx=10)

        ctk.CTkButton(card, text="Megtekintés", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=12, command=lambda b=book: self.open_book_details(b["id"], b["library_id"])).grid(row=0, column=2, padx=15)

    def open_community(self):
        from app.views.community_view import CommunityView
        self.app.show_frame(CommunityView, user=self.user)

    def open_event(self):
        from app.views.event_view import EventView
        self.app.show_frame(EventView, user=self.user)

    def open_book_details(self, book_id, library_id):
        from app.views.book_view import BookView
        self.app.show_frame(BookView, user=self.user, book_id=book_id, library_id=library_id)

    def open_library(self, library_id):
        from app.views.library_view import LibraryView
        self.app.show_frame(LibraryView, user=self.user, library_id=library_id)

    def open_profile(self):
        self.app.show_frame(ProfileView, user=self.user)

    def logout(self):
        from app.views.login_view import LoginView
        if messagebox.askyesno("Kijelentkezés", "Biztosan kijelentkezel?"):
            self.app.show_frame(LoginView)

    def on_resize(self, event):
        if event.width > 0 and event.height > 0:
            self.bg_image.configure(size=(event.width, event.height))
            self.glass.grid_configure(
                padx=max(int(event.width * 0.22), 220),
                pady=max(int(event.height * 0.15), 120)
            )