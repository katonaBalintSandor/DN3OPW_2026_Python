import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageEnhance, ImageFilter
import os
import datetime

from app.model.book_model import BookModel


class EditBookView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, admin=None, book_id=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.admin = admin
        self.book_id = book_id
        self.book_model = BookModel()

        self.selected_image_path = None
        self.image_saved = False
        self.save_button = None
        self.preview_image = None
        self.placeholder_image_path = "assets/images/placeholders/book.png"

        self.book = self.book_model.get_book_by_id(self.book_id, self.admin["library_id"])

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
        self.main.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.60, relheight=0.85)

        self.main.rowconfigure(1, weight=1)
        self.main.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.main, fg_color="#E8EEF3", height=70, corner_radius=15)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 0))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Könyv módosítása", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1a1a1a").grid(row=0, column=0, sticky="w", padx=20, pady=(8, 0))

        ctk.CTkLabel(header, text=f"Admin: {admin['lastname']} {admin['firstname']}", font=ctk.CTkFont(size=15), text_color="#333").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 12))

        ctk.CTkButton(header, text="Vissza", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, corner_radius=10, command=self.go_back).grid(row=0, column=1, rowspan=2, padx=20, pady=10, sticky="e")

        form = ctk.CTkScrollableFrame(self.main, fg_color="#F2F2F2", corner_radius=15)
        form.grid(row=1, column=0, sticky="nsew", padx=30, pady=15)
        form.grid_columnconfigure(0, weight=1)
        form.grid_anchor("center")

        row = [0]

        def add_label(text):
            ctk.CTkLabel(form, text=text, font=ctk.CTkFont(size=16, weight="bold"), text_color="#1a1a1a").grid(row=row[0], column=0, pady=(18, 0))
            row[0] += 1

        def add_entry(placeholder):
            e = ctk.CTkEntry(form, placeholder_text=placeholder, height=40, width=500, corner_radius=10, fg_color="#EDF2F7", text_color="#1a1a1a", border_color="#DDE6EE", border_width=2)
            e.grid(row=row[0], column=0, padx=10, pady=6)
            row[0] += 1
            return e

        add_label("Könyv címe:")
        self.title_entry = add_entry("Pl.: Harry Potter és a bölcsek köve")

        add_label("Szerző:")
        self.author_entry = add_entry("Pl.: J.K. Rowling")

        add_label("Kategória:")
        self.category_entry = add_entry("Pl.: Fantasy")

        add_label("Kiadás dátuma:")
        self.release_entry = add_entry("Pl.: 2001-06-26 (ÉÉÉÉ-HH-NN)")

        add_label("Mennyiség:")
        self.quantity_entry = add_entry("Pl.: 5")

        add_label("Leírás:")
        self.description_box = ctk.CTkTextbox(form, height=150, width=500, corner_radius=12, fg_color="#EDF2F7", border_color="#DDE6EE", text_color="#1a1a1a", border_width=2)
        self.description_box.grid(row=row[0], column=0, padx=10, pady=6)
        row[0] += 1

        add_label("Jelenlegi könyv borító:")

        self.image_preview_label = ctk.CTkLabel(form, text="", width=180, height=260, fg_color="#E5EAF0", corner_radius=12)
        self.image_preview_label.grid(row=row[0], column=0, pady=8)
        row[0] += 1

        add_label("Új kép kiválasztása (Opcionális):")

        ctk.CTkButton(form, text="Kép kiválasztása", fg_color="#5a89e8", hover_color="#4f7ad0", corner_radius=10, width=150, command=self.select_image).grid(row=row[0], column=0, pady=(5, 0))
        row[0] += 1

        current_picture = self.book.get("picture") if self.book else ""
        self.image_label = ctk.CTkLabel(form, text=current_picture if current_picture else "Nincs kiválasztva kép", text_color="#555")
        self.image_label.grid(row=row[0], column=0, pady=5)
        row[0] += 1

        ctk.CTkButton(form, text="Módosítás mentése", fg_color="#5cb85c", hover_color="#4fae52", height=45, width=500, corner_radius=12, font=ctk.CTkFont(size=18, weight="bold"), command=self.submit_changes).grid(row=row[0], column=0, padx=10, pady=25)

        self.fill_form()
        self.load_current_image_preview()

    def fill_form(self):
        if not self.book:
            messagebox.showerror("Hiba", "A könyv nem található!")
            self.go_back()
            return

        self.title_entry.insert(0, self.book.get("title", ""))
        self.author_entry.insert(0, self.book.get("author", ""))
        self.category_entry.insert(0, self.book.get("category", ""))

        release_date = self.book.get("release_date", "")
        self.release_entry.insert(0, str(release_date) if release_date else "")

        self.quantity_entry.insert(0, str(self.book.get("quantity", 0)))

        desc = self.book.get("description", "")
        self.description_box.insert("1.0", desc)

    def update_cover_preview(self, image_path=None):
        try:
            path = image_path

            if not path or not os.path.exists(path):
                path = self.placeholder_image_path

            if not os.path.exists(path):
                self.image_preview_label.configure(text="Placeholder kép nem található", image=None)
                return

            pil_image = Image.open(path).convert("RGB")
            pil_image.thumbnail((180, 260))

            self.preview_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)

            self.image_preview_label.configure(image=self.preview_image, text="")

        except Exception as e:
            self.image_preview_label.configure(text=f"A kép nem tölthető be:\n{e}", image=None)

    def load_current_image_preview(self):
        if not self.book:
            self.update_cover_preview()
            return

        filename = self.book.get("picture") or ""
        image_dir = "assets/images/books"
        image_path = os.path.join(image_dir, filename) if filename else None

        self.update_cover_preview(image_path)

    def select_image(self):
        path = filedialog.askopenfilename(title="Válassz képet", filetypes=[("Képek", "*.png;*.jpg;*.jpeg;*.webp")])

        if not path:
            return

        self.selected_image_path = path
        self.image_saved = False
        self.image_label.configure(text=os.path.basename(path))

        self.update_cover_preview(path)

        if self.save_button:
            self.save_button.destroy()

        self.save_button = ctk.CTkButton(self.image_label.master, text="Mentés könyvtárba", fg_color="#5a89e8", hover_color="#4f7ad0", corner_radius=10, width=180, command=self.save_image_to_library)
        self.save_button.grid(row=self.image_label.grid_info()["row"], column=0, pady=5)

    def save_image_to_library(self):
        if not self.selected_image_path:
            messagebox.showwarning("Nincs kép", "Először válassz egy képet!")
            return

        local_folder = "assets/images/books"
        java_folder = r"D:\xampp\htdocs\szakdolgozat_api\assets\images\books"

        os.makedirs(local_folder, exist_ok=True)
        os.makedirs(java_folder, exist_ok=True)

        filename = os.path.basename(self.selected_image_path)
        save_path_1 = os.path.join(local_folder, filename)
        save_path_2 = os.path.join(java_folder, filename)

        try:
            image = Image.open(self.selected_image_path)
            image.save(save_path_1)
            image.save(save_path_2)

            self.image_saved = True
            self.save_button.configure(state="disabled", text="Mentve")
            messagebox.showinfo("Siker", "A kép elmentve!")

        except Exception as e:
            messagebox.showerror("Hiba", f"Hiba történt:\n{e}")

    def submit_changes(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        category = self.category_entry.get().strip()
        release = self.release_entry.get().strip()
        desc = self.description_box.get("1.0", "end-1c").strip()
        qty_str = self.quantity_entry.get().strip()

        if not all([title, author, category, release, desc, qty_str]):
            messagebox.showwarning("Hiányzó adat", "Kérlek, tölts ki minden mezőt!")
            return

        try:
            parsed_date = datetime.datetime.strptime(release, "%Y-%m-%d")
            if parsed_date.strftime("%Y-%m-%d") != release:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Hibás dátum", "A kiadás dátumát teljes formátumban kell megadni:\nÉÉÉÉ-HH-NN")
            return

        if not qty_str.isdigit() or int(qty_str) < 0:
            messagebox.showwarning("Hibás mennyiség", "A mennyiségnek 0 vagy pozitív egész számnak kell lennie!")
            return

        quantity = int(qty_str)

        if self.selected_image_path:
            if not self.image_saved:
                messagebox.showwarning("Kép nincs elmentve", "Az új borítót előbb el kell menteni!")
                return
            picture = os.path.basename(self.selected_image_path)
        else:
            picture = self.book.get("picture", "")

        try:
            success = self.book_model.update_book(book_id=self.book_id, title=title, author=author, category=category, release_date=release, description=desc, picture=picture)

            if not success:
                messagebox.showerror("Hiba", "A könyv módosítása sikertelen!")
                return

            self.book_model.update_stock_quantity(book_id=self.book_id, library_id=self.admin["library_id"], quantity=quantity)

            messagebox.showinfo("Siker", "A könyv adatai sikeresen módosítva!")

            from app.views.admin_dashboard_view import AdminDashboardView
            self.app.show_frame(AdminDashboardView, admin=self.admin)

        except Exception as e:
            messagebox.showerror("Hiba", f"Hiba történt:\n{e}")

    def go_back(self):
        from app.views.admin_dashboard_view import AdminDashboardView
        self.app.show_frame(AdminDashboardView, admin=self.admin)