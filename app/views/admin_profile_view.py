import customtkinter as ctk
from PIL import Image, ImageEnhance, ImageFilter
import os
from tkinter import messagebox

from app.model.on_lease_model import OnLeaseModel
from app.model.library_model import LibraryModel
from app.model.book_model import BookModel


class AdminProfileView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, admin=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.admin = admin

        self.lease_model = OnLeaseModel()
        self.library_model = LibraryModel()
        self.book_model = BookModel()

        self.page_size = 10
        self.current_page = 1
        self.leases = []

        master.rowconfigure(0, weight=1)
        master.columnconfigure(0, weight=1)
        self.grid(row=0, column=0, sticky="nsew")

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg_path = "assets/images/backgrounds/home.jpg"
        bg_img = Image.open(bg_path)
        blurred = bg_img.filter(ImageFilter.GaussianBlur(radius=9))
        dark_bg = ImageEnhance.Brightness(blurred).enhance(0.35)
        self.bg_image = ctk.CTkImage(light_image=dark_bg, size=(1920, 1080))

        ctk.CTkLabel(self, text="", image=self.bg_image).grid(row=0, column=0, sticky="nsew")

        self.main = ctk.CTkFrame(self, fg_color="#F2F2F2", corner_radius=18)
        self.main.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.60, relheight=0.83)

        self.main.rowconfigure(2, weight=1)
        self.main.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.main, fg_color="#E8EEF3", corner_radius=12)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)

        library = self.library_model.get_library_by_id(admin["library_id"])

        ctk.CTkLabel(header, text="Itt láthatod a könyvtáradból kikölcsönzött könyveket", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1a1a1a").grid(row=0, column=0, sticky="w", padx=20, pady=(8, 0))

        ctk.CTkLabel(header, text=f"Admin: {admin['lastname']} {admin['firstname']} – Kölcsönzések kezelése", font=ctk.CTkFont(size=15), text_color="#333").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))

        ctk.CTkButton(header, text="Vissza", fg_color="#5a89e8", hover_color="#4f7ad0", width=110, corner_radius=10, command=self.go_back).grid(row=0, column=1, rowspan=2,padx=20, pady=10, sticky="e")

        self.scroll = ctk.CTkScrollableFrame(self.main, fg_color="#F2F2F2", corner_radius=12)
        self.scroll.grid(row=2, column=0, sticky="nsew",padx=20, pady=(0, 10))
        self.scroll.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(self.main, fg_color="#E8EEF3", corner_radius=12)
        pagination.grid(row=3, column=0, sticky="ew", padx=20, pady=(10, 20))
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Elemek:", text_color="#1a1a1a", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=15)

        self.page_size_select = ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], command=self.change_page_size, fg_color="#5a89e8", button_color="#4f7ad0")
        self.page_size_select.grid(row=0, column=1, sticky="w")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", fg_color="#5a89e8", hover_color="#4f7ad0", width=100, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", text_color="#1a1a1a", font=ctk.CTkFont(size=14, weight="bold"))
        self.page_label.grid(row=0, column=4, padx=10)

        self.load_data()

    def load_data(self):
        self.leases = self.lease_model.get_leases_by_library(self.admin["library_id"])
        self.current_page = 1
        self.render_page()

    def render_page(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        total = len(self.leases)
        pages = max(1, (total + self.page_size - 1) // self.page_size)

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * self.page_size
        end = start + self.page_size

        for i, lease in enumerate(self.leases[start:end]):
            self.render_lease_card(lease, i)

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

    def render_lease_card(self, lease, row):
        card = ctk.CTkFrame(
            self.scroll, fg_color="#EDF2F7",
            corner_radius=12
        )
        card.grid(row=row, column=0, sticky="ew", padx=10, pady=8)
        card.grid_columnconfigure(1, weight=1)

        image_path = f"assets/images/books/{lease['picture']}"
        if not os.path.exists(image_path):
            image_path = "assets/images/placeholders/book.png"

        img = Image.open(image_path).resize((110, 150))
        ctk_img = ctk.CTkImage(img)

        ctk.CTkLabel(card, image=ctk_img, text="").grid(row=0, column=0, padx=15, pady=10)

        info = (
            f"Cím: {lease['title']}\n"
            f"Szerző: {lease['author']}\n"
            f"Kategória: {lease['category']}\n"
            f"Kölcsönözte: {lease['username']}\n"
            f"Dátum: {lease['leased_date']}"
        )

        ctk.CTkLabel(card, text=info, justify="left", font=ctk.CTkFont(size=14, weight="bold"), text_color="#111").grid(row=0, column=1, sticky="w", padx=10)

        ctk.CTkButton(card, text="Visszavétel", fg_color="#5cb85c", hover_color="#4cae4c", width=140, height=32, corner_radius=10, command=lambda l=lease: self.return_lease(l)).grid(row=0, column=2, padx=20, sticky="e")

    def return_lease(self, lease):
        if not messagebox.askyesno("Megerősítés", f"Biztos visszavetted a(z) '{lease['title']}' könyvet?"):
            return

        ok = self.lease_model.mark_as_returned(lease["lease_id"])

        if ok:
            messagebox.showinfo("Siker", "A könyv sikeresen visszavéve!")
            self.load_data()
            self.update_idletasks()
        else:
            messagebox.showerror("Hiba", "Nem sikerült a könyv visszavétele!")

    def go_back(self):
        from app.views.admin_dashboard_view import AdminDashboardView
        self.app.show_frame(AdminDashboardView, admin=self.admin)
