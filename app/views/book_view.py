import os
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image, ImageFilter, ImageEnhance

from app.model.book_model import BookModel
from app.model.db import get_connection


class BookView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None, book_id=None, library_id=None):
        super().__init__(master, fg_color="transparent")

        self.connection = get_connection()
        self.app = app_reference
        self.user = user
        self.book_id = book_id
        self.library_id = library_id
        self.book_model = BookModel()

        self.book = self.book_model.get_book_by_id(self.book_id, self.library_id)

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.build_content()

    def build_content(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.book = self.book_model.get_book_by_id(self.book_id, self.library_id)

        bg_path = "assets/images/backgrounds/home.jpg"
        bg_img = Image.open(bg_path)
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=3))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.6)

        self.bg_image = ctk.CTkImage(light_image=dark_bg, dark_image=dark_bg, size=(1920, 1080))
        self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        self.bg_label.place(relx=0.5, rely=0.5, anchor="center")

        main_frame = ctk.CTkFrame(self, fg_color="#f8f9fb", corner_radius=20)
        main_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.7, relheight=0.75)
        main_frame.grid_propagate(False)
        main_frame.columnconfigure(1, weight=1)

        ctk.CTkLabel(main_frame, text=self.book["title"], font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e1e1e").grid(row=0, column=0, columnspan=2, pady=(30, 20))

        image_dir = "assets/images/books"
        filename = self.book.get("picture") or ""
        image_path = os.path.join(image_dir, filename)

        if not os.path.exists(image_path):
            image_path = "assets/images/placeholders/book.png"

        img = Image.open(image_path).resize((130, 185))
        self.ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(130, 185))

        ctk.CTkLabel(main_frame, image=self.ctk_img, text="").grid(row=1, column=0, rowspan=5, padx=25, pady=(0, 10))

        info_values = [
            ("Cím", self.book["title"]),
            ("Szerző", self.book["author"]),
            ("Kategória", str(self.book["category"])),
            ("Kiadás dátuma", str(self.book["release_date"])),
        ]

        for i, (label, value) in enumerate(info_values, start=1):
            ctk.CTkLabel(main_frame, text=f"{label}: {value}", font=ctk.CTkFont(size=16), text_color="#333", anchor="w").grid(row=i, column=1, sticky="w", padx=20, pady=5)

        self.quantity_label = ctk.CTkLabel(main_frame, text=f"Készleten: {self.book['quantity']}", font=ctk.CTkFont(size=16), text_color="#333", anchor="w")
        self.quantity_label.grid(row=5, column=1, sticky="w", padx=20, pady=5)

        desc_frame = ctk.CTkFrame(main_frame, fg_color="#eef3f7", corner_radius=10)
        desc_frame.grid(row=8, column=0, columnspan=2, padx=25, pady=(10, 25), sticky="nsew")

        desc_box = ctk.CTkTextbox(desc_frame, width=600, height=150, wrap="word", fg_color="#eef3f7", text_color="#333", font=ctk.CTkFont(size=15))
        desc_text = self.book.get("description") or "Nincs leírás ehhez a könyvhöz."
        desc_box.insert("1.0", desc_text)
        desc_box.pack(padx=10, pady=10, fill="both", expand=True)
        desc_box.configure(state="disabled")

        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.grid(row=9, column=0, columnspan=3, pady=(25, 15))

        self.lease_button = ctk.CTkButton(button_frame, text="Kölcsönzés", width=140, height=40, fg_color="#2ecc71", hover_color="#27ae60", text_color="white", corner_radius=8, command=self.lease_book)
        self.lease_button.grid(row=0, column=0, padx=20)

        back_button = ctk.CTkButton(button_frame, text="Vissza", width=100, height=35, fg_color="#4a90e2", hover_color="#357ABD", text_color="white", corner_radius=8, command=self.go_back)
        back_button.grid(row=0, column=1, padx=20)

        back_home_button = ctk.CTkButton(button_frame, text="Vissza a főmenübe", width=170, height=35, fg_color="#4a90e2", hover_color="#357ABD", text_color="white", corner_radius=8, command=self.go_home_back)
        back_home_button.grid(row=0, column=2, padx=20)

        if self.book["quantity"] <= 0:
            self.lease_button.configure(state="disabled", text="Nincs készleten", fg_color="#aaaaaa", hover_color="#aaaaaa")

    def lease_book(self):
        try:
            success = self.book_model.lease_book(self.user["id"], self.library_id, self.book_id)

            if success:
                messagebox.showinfo("Sikeres kölcsönzés", f"Sikeresen kikölcsönözted a(z) '{self.book['title']}' könyvet.")

                self.book_model.close_connection()
                self.book_model = BookModel()

                self.refresh_view()
            else:
                messagebox.showwarning("Nincs készleten", "Sajnáljuk, ez a könyv jelenleg nem elérhető.")

        except Exception as e:
            messagebox.showerror("Hiba", f"Hiba történt: {e}")

    def refresh_view(self):
        self.build_content()

    def go_home_back(self):
        from app.views.home_view import HomeView
        self.app.show_frame(HomeView, user=self.user)

    def go_back(self):
        from app.views.library_view import LibraryView
        self.app.show_frame(LibraryView, user=self.user, library_id=self.library_id)