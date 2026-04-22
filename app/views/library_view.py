import os
from tkinter import Toplevel, Canvas, Label
import customtkinter as ctk
from PIL import Image, ImageEnhance, ImageFilter, ImageTk
from app.model.library_model import LibraryModel
from app.model.book_model import BookModel


class LibraryView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None, library_id=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user
        self.library_id = library_id
        self.library_model = LibraryModel()
        self.book_model = BookModel()

        self.current_page = 1
        self.books_per_page = ctk.IntVar(value=10)

        self.all_books = []
        self.filtered_books = []

        bg_img = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=9))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(light_image=dark_bg, size=(1920, 1080))

        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.library = self.library_model.get_library_by_id(library_id)

        self.glass_panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D9D9D9")
        self.glass_panel.grid(row=0, column=0, padx=200, pady=80, sticky="nsew")
        self.glass_panel.grid_columnconfigure(0, weight=1)
        self.glass_panel.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self.glass_panel, fg_color="#E8EEF3", corner_radius=20)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        image_frame = ctk.CTkFrame(header, fg_color="transparent")
        image_frame.grid(row=0, column=0, rowspan=2, padx=20)

        img_path = f"assets/images/libraries/{self.library['picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/library.png"

        img = Image.open(img_path).resize((140, 90))
        ctk_img = ctk.CTkImage(light_image=img, size=(140, 90))

        img_lbl = ctk.CTkLabel(image_frame, image=ctk_img, text="")
        img_lbl.grid(row=0, column=0, pady=5)
        img_lbl.configure(cursor="hand2")
        img_lbl.bind("<Button-1>", lambda e: self.show_full_image(img_path))

        ctk.CTkLabel(header, text=f"{self.library['name']} ({self.library['city']})", font=ctk.CTkFont(size=28, weight="bold"),text_color="#1A1A1A").grid(row=0, column=1, sticky="w", padx=(10, 0))

        ctk.CTkLabel(header, text="Keresd meg a könyvet cím, szerző vagy kategória alapján", font=ctk.CTkFont(size=16), text_color="#444").grid(row=1, column=1, sticky="w", padx=(10, 0))

        ctk.CTkButton(header, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=140, height=40, corner_radius=10, command=self.go_back).grid(row=0, column=2, rowspan=2, padx=20)

        search_frame = ctk.CTkFrame(self.glass_panel, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, height=40, corner_radius=12, placeholder_text="Keresés: cím / szerző / kategória...")
        self.search_entry.grid(row=0, column=0, padx=20, sticky="ew")

        ctk.CTkButton( search_frame, text="Keresés", fg_color="#5A8DF0", hover_color="#4476D6", width=140, height=40, corner_radius=12, command=self.perform_search).grid(row=0, column=1, padx=(10, 20))

        self.book_scroll = ctk.CTkScrollableFrame(self.glass_panel, fg_color="#EDF2F7", corner_radius=20)
        self.book_scroll.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        self.book_scroll.grid_columnconfigure(0, weight=1)

        self.pagination = ctk.CTkFrame(self.glass_panel, fg_color="#E8EEF3", corner_radius=15)
        self.pagination.grid(row=4, column=0, sticky="ew", padx=20, pady=(5, 20))
        self.pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.pagination, text="Megjelenített könyvek:", font=ctk.CTkFont(size=14), text_color="#1A1A1A").grid(row=0, column=0, padx=15)

        ctk.CTkOptionMenu(self.pagination, values=["10", "15", "20"], variable=self.books_per_page, fg_color="#5A8DF0", button_color="#4476D6", command=lambda _: self.refresh()).grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(self.pagination, text="Előző", fg_color="#5A8DF0", hover_color="#4476D6", width=120, corner_radius=10, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(self.pagination, text="Következő", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=10, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(self.pagination, text="1 / 1", font=ctk.CTkFont(size=14, weight="bold"), text_color="#1A1A1A")
        self.page_label.grid(row=0, column=4, padx=10)

        self.load_all_books()

        self.bind("<Configure>", self.on_resize)

    def load_all_books(self):
        self.all_books = self.book_model.get_books_by_library(self.library_id)
        self.filtered_books = self.all_books.copy()
        self.current_page = 1
        self.refresh()

    def perform_search(self):
        query = self.search_entry.get().strip().lower()

        if not query:
            self.filtered_books = self.all_books.copy()
        else:
            self.filtered_books = [
                b for b in self.all_books
                if query in f"{b['title']} {b['author']} {b['category']}".lower()
            ]

        self.current_page = 1
        self.refresh()

    def refresh(self):
        for w in self.book_scroll.winfo_children():
            w.destroy()

        limit = int(self.books_per_page.get())
        total_books = len(self.filtered_books)

        pages = max(1, (total_books + limit - 1) // limit)

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * limit
        end = start + limit
        page_books = self.filtered_books[start:end]

        if not page_books:
            ctk.CTkLabel(self.book_scroll, text="Nincs találat", font=ctk.CTkFont(size=16, weight="bold"), text_color="#333").grid(row=0, column=0, pady=20)
            return

        for i, b in enumerate(page_books):
            card = ctk.CTkFrame(self.book_scroll, fg_color="#E7ECF2", corner_radius=18, border_width=1, border_color="#D0D7DE")
            card.grid(row=i, column=0, pady=10, padx=15, sticky="ew")
            card.grid_columnconfigure(1, weight=1)

            img_path = f"assets/images/books/{b['picture']}"
            if not os.path.exists(img_path):
                img_path = "assets/images/placeholders/book.png"

            img = Image.open(img_path).resize((100, 140))
            ctk_img = ctk.CTkImage(light_image=img, size=(100, 140))

            ctk.CTkLabel(card, text="", image=ctk_img).grid(row=0, column=0, padx=15, pady=15)

            info = (
                f"{b['title']} — {b['author']}\n"
                f"Kategória: {b['category']}\n"
                f"Készlet: {b['quantity']}"
            )

            ctk.CTkLabel(card, text=info, justify="left", anchor="w", font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A").grid(row=0, column=1, sticky="w")

            ctk.CTkButton(card, text="Részletek", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=12, command=lambda book_id=b["id"]: self.open_book_details(book_id)).grid(row=0, column=2, padx=15)

    def next_page(self):
        limit = int(self.books_per_page.get())
        total = len(self.filtered_books)
        pages = max(1, (total + limit - 1) // limit)

        if self.current_page < pages:
            self.current_page += 1
            self.refresh()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh()

    def show_full_image(self, path):
        popup = Toplevel(self)
        popup.configure(bg="#1e1e1e")
        popup.grab_set()  # lock focus

        img = Image.open(path)
        w, h = img.size

        sw = popup.winfo_screenwidth()
        sh = popup.winfo_screenheight()

        max_w, max_h = int(sw * 0.9), int(sh * 0.9)

        scale = min(max_w / w, max_h / h, 1)
        if scale < 1:
            img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

        tk_img = ImageTk.PhotoImage(img)

        win_w = img.width + 80
        win_h = img.height + 120

        pos_x = int((sw - win_w) / 2)
        pos_y = int((sh - win_h) / 2)

        popup.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")

        Label(popup, image=tk_img, bg="#1e1e1e").pack(pady=20)
        popup.image = tk_img

        ctk.CTkButton(popup, text="Bezárás", fg_color="#5A8DF0", hover_color="#4476D6", width=140, corner_radius=10, command=popup.destroy).pack(pady=10)

    def open_book_details(self, book_id):
        from app.views.book_view import BookView
        self.app.show_frame(BookView, user=self.user, book_id=book_id, library_id=self.library_id)

    def go_back(self):
        from app.views.home_view import HomeView
        self.app.show_frame(HomeView, user=self.user)

    def on_resize(self, event):
        if event.width > 0 and event.height > 0:
            self.bg_image.configure(size=(event.width, event.height))
