import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageEnhance, ImageFilter

from app.model.library_model import LibraryModel
from app.model.book_model import BookModel


class AdminDashboardView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, admin=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.admin = admin
        self.library_model = LibraryModel()
        self.book_model = BookModel()

        self.current_page = 1
        self.books_per_page = ctk.IntVar(value=10)
        self.all_books = []
        self.book_images = []

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg_path = "assets/images/backgrounds/home.jpg"
        bg_img = Image.open(bg_path)
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=9))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(light_image=dark_bg, size=(1920, 1080))
        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.glass_panel = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=25, border_width=1, border_color="#D9D9D9")
        self.glass_panel.grid(row=0, column=0, padx=200, pady=80, sticky="nsew")
        self.glass_panel.grid_columnconfigure(0, weight=1)
        self.glass_panel.grid_rowconfigure(3, weight=1)

        self.header = ctk.CTkFrame(self.glass_panel, fg_color="#E8EEF3", corner_radius=20)
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")

        fullname = f"{self.admin['lastname']} {self.admin['firstname']}"
        lib = self.library_model.get_library_by_id(self.admin["library_id"])
        lib_name = lib["name"] if lib else "Ismeretlen könyvtár"

        self.header.grid_columnconfigure(0, weight=1)
        for c in range(1, 5):
            self.header.grid_columnconfigure(c, weight=0)

        ctk.CTkLabel(self.header, text=f"Üdvözöllek, {fullname}!", font=ctk.CTkFont(size=32, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, padx=20, sticky="w")

        ctk.CTkLabel(self.header, text=f"Te a(z) {lib_name} adminja vagy", font=ctk.CTkFont(size=18), text_color="#444").grid(row=1, column=0, padx=20, sticky="w")

        ctk.CTkLabel(self.header, text="Itt található az összes könyv a könyvtárban", font=ctk.CTkFont(size=18), text_color="#444").grid(row=2, column=0, padx=20, sticky="w")

        btn_style = {"width": 140, "height": 40, "corner_radius": 10}

        ctk.CTkButton(self.header, text="Profilom", fg_color="#5A8DF0", hover_color="#4476D6", command=self.open_profile, **btn_style).grid(row=0, column=1, padx=5)

        ctk.CTkButton(self.header, text="Közösség", fg_color="#5A8DF0", hover_color="#4476D6", command=self.open_community,**btn_style).grid(row=0, column=2, padx=5)

        ctk.CTkButton(self.header, text="Események", fg_color="#5A8DF0", hover_color="#4476D6", command=self.open_admin_event, **btn_style).grid(row=0, column=3, padx=5)

        ctk.CTkButton(self.header, text="Kijelentkezés", fg_color="#E25C5C", hover_color="#C94A4A", command=self.logout, **btn_style).grid(row=0, column=4, padx=5)

        self.book_scroll = ctk.CTkScrollableFrame(self.glass_panel, fg_color="#EDF2F7", corner_radius=20)
        self.book_scroll.grid(row=3, column=0, padx=20, pady=(10, 5), sticky="nsew")
        self.book_scroll.grid_columnconfigure(0, weight=1)

        self.pagination = ctk.CTkFrame(self.glass_panel, fg_color="#E8EEF3", corner_radius=15)
        self.pagination.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.pagination, text="Megjelenített könyvek:", font=ctk.CTkFont(size=14), text_color="#1A1A1A").grid(row=0, column=0, padx=15)

        ctk.CTkOptionMenu(self.pagination, values=["10", "15", "20"], variable=self.books_per_page, fg_color="#5A8DF0", button_color="#4476D6", command=lambda _: self.change_books_per_page()).grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(self.pagination, text="Előző", fg_color="#5A8DF0", hover_color="#4476D6", width=120, corner_radius=10, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(self.pagination, text="Következő", fg_color="#5A8DF0", hover_color="#4476D6", width=130, corner_radius=10, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(self.pagination, text="1 / 1", font=ctk.CTkFont(size=14, weight="bold"), text_color="#1A1A1A")
        self.page_label.grid(row=0, column=4, padx=10)

        ctk.CTkButton(self.glass_panel, text="Könyv hozzáadása", fg_color="#5A8DF0", hover_color="#4476D6", width=240, height=45, corner_radius=12, font=ctk.CTkFont(size=16, weight="bold"), text_color="white", command=self.add_book).grid(row=5, column=0, pady=(10, 20))

        self.load_all_books()
        self.bind("<Configure>", self.on_resize)

    def load_all_books(self):
        self.all_books = self.book_model.get_books_by_library(self.admin["library_id"])
        self.current_page = 1
        self.refresh_books()

    def change_books_per_page(self):
        self.current_page = 1
        self.refresh_books()

    def refresh_books(self):
        for w in self.book_scroll.winfo_children():
            w.destroy()

        self.book_images.clear()

        limit = int(self.books_per_page.get())
        total_books = len(self.all_books)
        pages = max(1, (total_books + limit - 1) // limit)

        if self.current_page > pages:
            self.current_page = pages

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * limit
        end = start + limit
        books = self.all_books[start:end]

        if not books:
            ctk.CTkLabel(self.book_scroll, text="Nincsenek könyvek", font=ctk.CTkFont(size=18, weight="bold"), text_color="#333").grid(row=0, column=0, pady=20)
            return

        for i, book in enumerate(books):
            self.create_book_card(book, i)

    def next_page(self):
        limit = int(self.books_per_page.get())
        pages = max(1, (len(self.all_books) + limit - 1) // limit)
        if self.current_page < pages:
            self.current_page += 1
            self.refresh_books()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh_books()

    def create_book_card(self, book, row):
        card = ctk.CTkFrame(self.book_scroll, fg_color="#E7ECF2", corner_radius=18, border_width=1, border_color="#D0D7DE")
        card.grid(row=row, column=0, padx=10, pady=10, sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        img_path = f"assets/images/books/{book['picture']}"
        if not os.path.exists(img_path):
            img_path = "assets/images/placeholders/book.png"

        img = Image.open(img_path).resize((120, 160))
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 160))
        self.book_images.append(ctk_img)

        ctk.CTkLabel(card, image=ctk_img, text="").grid(row=0, column=0, rowspan=2, padx=15, pady=15)

        info = (
            f"Cím: {book['title']}\n"
            f"Szerző: {book['author']}\n"
            f"Kategória: {book['category']}\n"
            f"Mennyiség: {book['quantity']}"
        )

        ctk.CTkLabel(card, text=info, font=ctk.CTkFont(size=15, weight="bold"), text_color="#1A1A1A", justify="left").grid(row=0, column=1, rowspan=2, sticky="w", padx=10)

        ctk.CTkButton(card, text="Mennyiség módosítása", fg_color="#5a89e8", hover_color="#4575d4", corner_radius=12, width=180, command=lambda b=book: self.open_quantity_popup(b)).grid(row=0, column=2, padx=20, pady=(15, 8))

        ctk.CTkButton(card, text="Módosítás", fg_color="#5a89e8", hover_color="#4575d4", corner_radius=12, width=180, command=lambda book_id=book["id"]: self.open_edit_book(book_id)).grid(row=1, column=2, padx=20, pady=(8, 15))

    def open_quantity_popup(self, book):
        popup = ctk.CTkToplevel(self)
        popup.title("Mennyiség módosítása")
        popup.geometry("380x240")
        popup.grab_set()
        popup.configure(fg_color="#F2F2F2")

        self.center_popup(popup, 380, 240)

        ctk.CTkLabel(popup, text=f"Könyv: {book['title']}", font=ctk.CTkFont(size=18, weight="bold"), text_color="#222").pack(pady=15)

        qty_var = ctk.StringVar(value=str(book["quantity"]))
        entry = ctk.CTkEntry(popup, width=200, textvariable=qty_var)
        entry.pack(pady=10)
        entry.focus()

        def save():
            if not qty_var.get().isdigit():
                messagebox.showerror("Hiba", "A mennyiség csak szám lehet!")
                return

            ok = self.book_model.update_quantity(self.admin["library_id"], book["id"], int(qty_var.get()))

            if ok:
                popup.destroy()
                self.load_all_books()
                messagebox.showinfo("Siker", "Mennyiség módosítva!")
            else:
                messagebox.showerror("Hiba", "Nem sikerült frissíteni!")

        ctk.CTkButton(popup, text="Mentés", fg_color="#4CAF50", hover_color="#3C943F", corner_radius=12, width=140, command=save).pack(pady=5)

        ctk.CTkButton(popup, text="Mégse", fg_color="#E25C5C", hover_color="#C94A4A", corner_radius=12, width=140, command=popup.destroy).pack(pady=5)

    def center_popup(self, popup, width, height):
        popup.update_idletasks()
        parent = self.winfo_toplevel()
        x = parent.winfo_rootx() + parent.winfo_width() // 2 - width // 2
        y = parent.winfo_rooty() + parent.winfo_height() // 2 - height // 2
        popup.geometry(f"{width}x{height}+{x}+{y}")

    def add_book(self):
        from app.views.add_book_view import AddBookView
        self.app.show_frame(AddBookView, admin=self.admin)

    def open_edit_book(self, book_id):
        from app.views.edit_book_view import EditBookView
        self.app.show_frame(EditBookView, admin=self.admin, book_id=book_id)

    def open_admin_event(self):
        from app.views.admin_event_view import AdminEventView
        self.app.show_frame(AdminEventView, admin=self.admin)

    def open_profile(self):
        from app.views.admin_profile_view import AdminProfileView
        self.app.show_frame(AdminProfileView, admin=self.admin)

    def open_community(self):
        from app.views.admin_community_view import AdminCommunityView
        self.app.show_frame(AdminCommunityView, user=self.admin)

    def logout(self):
        from app.views.login_view import LoginView
        if messagebox.askyesno("Kijelentkezés", "Biztosan kijelentkezel?"):
            self.app.show_frame(LoginView)

    def on_resize(self, event):
        if event.width > 0 and event.height > 0:
            self.bg_image.configure(size=(event.width, event.height))