import re
import bcrypt
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageFilter, ImageEnhance
from app.model.user_model import UserModel
from app.model.book_model import BookModel


class ProfileView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.user = user
        self.user_model = UserModel()
        self.book_model = BookModel()

        self.page_size = 10
        self.current_page = 1
        self.leased_books = []
        self.filtered_books = []
        self.show_pending_only = False

        master.rowconfigure(0, weight=1)
        master.columnconfigure(0, weight=1)
        self.grid(row=0, column=0, sticky="nsew")

        bg_img = Image.open("assets/images/backgrounds/home.jpg")
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=9))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.35)

        self.bg_image = ctk.CTkImage(light_image=dark_bg, size=(1920, 1080))
        ctk.CTkLabel(self, text="", image=self.bg_image).place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)

        self.main = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=18)
        self.main.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.60, relheight=0.83)

        self.main.rowconfigure(5, weight=1)
        self.main.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.main, fg_color="#E8EEF3", corner_radius=12)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Profilom", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1a1a1a").grid(row=0, column=0, sticky="w", padx=20, pady=(8, 0))

        ctk.CTkLabel(header, text=f"{user['firstname']} {user['lastname']} - Felhasználói adatok", font=ctk.CTkFont(size=15), text_color="#333").grid(row=1, column=0, sticky="w", padx=20)

        ctk.CTkButton(header, text="Vissza", fg_color="#5a89e8", hover_color="#4f7ad0", width=110, corner_radius=10, command=self.go_back).grid(row=0, column=1, rowspan=2, padx=20, pady=10, sticky="e")

        card = ctk.CTkFrame(self.main, fg_color="#EDF2F7", corner_radius=12)
        card.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        user_data = self.user_model.get_user_by_id(self.user["id"])
        info_fields = [
            f"Név: {user_data['firstname']} {user_data['lastname']}",
            f"Felhasználónév: {user_data['username']}",
            f"E-mail: {user_data['email']}",
        ]

        for i, text in enumerate(info_fields):
            ctk.CTkLabel(card, text=text, font=ctk.CTkFont(size=15), text_color="#1a1a1a", anchor="w").grid(row=i, column=0, sticky="w", padx=20, pady=5)

        ctk.CTkButton(card, text="Jelszó módosítása", fg_color="#ffa94d", hover_color="#ff922b", text_color="black", width=180, command=self.change_password_popup).grid(row=3, column=0, sticky="w", padx=20, pady=(10, 15))

        ctk.CTkLabel(self.main, text="Kölcsönzött könyveim", font=ctk.CTkFont(size=20, weight="bold"), text_color="#1a1a1a").grid(row=2, column=0, sticky="w", padx=30)

        self.pending_checkbox = ctk.CTkCheckBox(self.main, text="Csak a függőben lévők mutatása", text_color="#1a1a1a", command=self.toggle_pending_filter)
        self.pending_checkbox.grid(row=3, column=0, sticky="w", padx=30, pady=(5, 5))

        self.books_frame = ctk.CTkScrollableFrame(self.main, fg_color="#F2F2F2", corner_radius=12)
        self.books_frame.grid(row=5, column=0, sticky="nsew",
                              padx=20, pady=(0, 10))
        self.books_frame.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(self.main, fg_color="#E8EEF3", corner_radius=12)
        pagination.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 10))
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Elemek:", text_color="#1a1a1a", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=10)

        self.page_size_select = ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], fg_color="#5a89e8", button_color="#4f7ad0", command=self.change_page_size)
        self.page_size_select.grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", fg_color="#5a89e8", hover_color="#4f7ad0", width=100, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", font=ctk.CTkFont(size=14, weight="bold"), text_color="#1a1a1a")
        self.page_label.grid(row=0, column=4, padx=10)

        self.load_all_books()

    def load_all_books(self):
        self.leased_books = self.book_model.get_leased_books_for_user(self.user["id"])
        self.apply_filter()

    def apply_filter(self):
        if self.show_pending_only:
            self.filtered_books = [b for b in self.leased_books if b["returned_date"] is None]
        else:
            self.filtered_books = list(self.leased_books)

        self.current_page = 1
        self.render_page()

    def toggle_pending_filter(self):
        self.show_pending_only = bool(self.pending_checkbox.get())
        self.apply_filter()

    def render_page(self):
        for widget in self.books_frame.winfo_children():
            widget.destroy()

        total = len(self.filtered_books)
        pages = max(1, (total + self.page_size - 1) // self.page_size)

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * self.page_size
        end = start + self.page_size
        page_books = self.filtered_books[start:end]

        if not page_books:
            ctk.CTkLabel(self.books_frame, text="Nincs megjeleníthető könyv", font=ctk.CTkFont(size=15, weight="bold"), text_color="#333").grid(row=0, column=0, pady=20)
            return

        for i, b in enumerate(page_books):
            card = ctk.CTkFrame(self.books_frame, fg_color="#EDF2F7", corner_radius=12)
            card.grid(row=i, column=0, sticky="ew", padx=10, pady=8)
            card.grid_columnconfigure(0, weight=1)

            text = (
                f"{b['title']} — {b['author']}\n"
                f"Könyvtár: {b['library_name']}\n"
                f"Kölcsönzés: {b['leased_date']}\n"
                f"Visszaadás: {b['returned_date'] or '—'}"
            )

            ctk.CTkLabel(card, text=text, justify="left", text_color="#111", font=ctk.CTkFont(size=14), anchor="w").grid(row=0, column=0, padx=15, pady=10, sticky="w")

            if b["returned_date"] is None:
                ctk.CTkButton(card, text="Visszaadás", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, corner_radius=10, command=lambda lease_id=b["lease_id"], book_id=b["book_id"], library_id=b["library_id"]: self.return_book(lease_id, book_id, library_id)).grid(row=0, column=1, padx=15, pady=10)

    def change_page_size(self, value):
        self.page_size = int(value)
        self.current_page = 1
        self.render_page()

    def next_page(self):
        self.current_page += 1
        self.render_page()

    def prev_page(self):
        self.current_page -= 1
        self.render_page()

    def change_password_popup(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Jelszó módosítása")
        popup.geometry("420x260")
        popup.grab_set()
        popup.configure(fg_color="#F2F2F2")

        self.center_popup(popup, 420, 260)

        ctk.CTkLabel(popup, text="Új jelszó beállítása", font=ctk.CTkFont(size=20, weight="bold"), text_color="#222").pack(pady=(15, 5))

        form = ctk.CTkFrame(popup, fg_color="#F2F2F2")
        form.pack(pady=5, padx=20, fill="both", expand=True)

        new_pw = ctk.CTkEntry(form, placeholder_text="Új jelszó", show="*", width=240)
        new_pw.pack(pady=10)

        confirm_pw = ctk.CTkEntry(form, placeholder_text="Jelszó megerősítése", show="*",width=240)
        confirm_pw.pack(pady=10)

        def save_password():
            pw1 = new_pw.get().strip()
            pw2 = confirm_pw.get().strip()

            if not all([pw1, pw2]):
                messagebox.showwarning("Hiányzó adat", "Kérlek töltsd ki az összes mezőt.")
                return

            if len(pw1) < 8:
                messagebox.showwarning("Rövid jelszó","A jelszónak legalább 8 karakternek kell lennie!")
                return
            if not(re.search(r"[a-z]", pw1) or re.search(r"[A-Z]", pw1) or re.search(r"[\W_]", pw1)):
                messagebox.showwarning("Gyenge jelszó","A jelszónak tartalmaznia kell kis és nagybetűt, valamint speciális karaktert!")
                return

            if pw1 != pw2:
                messagebox.showerror("Hiba", "A jelszavak nem egyeznek!")
                return

            self.user_model.update_password(self.user["id"], pw1)
            messagebox.showinfo("Siker", "A jelszó sikeresen módosítva!")
            popup.destroy()

        ctk.CTkButton(popup, text="Mentés", fg_color="#4CAF50", hover_color="#3C943F", corner_radius=12, width=140, command=save_password).pack(pady=(5, 0))

        ctk.CTkButton(popup, text="Mégse", fg_color="#E25C5C", hover_color="#C94A4A", corner_radius=12, width=140, command=popup.destroy).pack(pady=(5, 12))

    def center_popup(self, popup, width, height):
        popup.update_idletasks()
        parent = self.winfo_toplevel()
        x = parent.winfo_rootx() + parent.winfo_width() // 2 - width // 2
        y = parent.winfo_rooty() + parent.winfo_height() // 2 - height // 2
        popup.geometry(f"{width}x{height}+{x}+{y}")

    def return_book(self, lease_id, book_id, library_id):
        if self.book_model.return_book(lease_id, book_id, library_id):
            messagebox.showinfo("Siker", "A könyv visszaadva!")

            self.book_model.close_connection()
            self.book_model = BookModel()

            self.load_all_books()
        else:
            messagebox.showerror("Hiba", "Nem sikerült visszaadni a könyvet.")

    def go_back(self):
        from app.views.home_view import HomeView
        self.app.show_frame(HomeView, user=self.user)
