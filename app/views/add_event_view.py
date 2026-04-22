import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageEnhance, ImageFilter
import os
import datetime

from app.model.event_model import EventModel


class AddEventView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, admin=None):
        super().__init__(master, fg_color="transparent")

        self.app = app_reference
        self.admin = admin
        self.event_model = EventModel()

        self.selected_image_path = None
        self.image_saved = False
        self.save_button = None

        self.placeholder_image_path = "assets/images/placeholders/book.png"
        self.preview_image = None

        master.rowconfigure(0, weight=1)
        master.columnconfigure(0, weight=1)
        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        bg_path = "assets/images/backgrounds/home.jpg"
        bg_img = Image.open(bg_path)
        blurred = bg_img.filter(ImageFilter.GaussianBlur(9))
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

        ctk.CTkLabel(header, text="Esemény hozzáadása", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1a1a1a").grid(row=0, column=0, sticky="w", padx=20, pady=(8, 0))

        ctk.CTkLabel(header, text=f"Admin: {admin['lastname']} {admin['firstname']}", font=ctk.CTkFont(size=15), text_color="#333").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 12))

        ctk.CTkButton(header, text="Vissza", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, corner_radius=10, command=self.go_back).grid(row=0, column=1, rowspan=2, padx=20, pady=10, sticky="e")

        form = ctk.CTkScrollableFrame(self.main, fg_color="#F2F2F2", corner_radius=15)
        form.grid(row=1, column=0, sticky="nsew", padx=30, pady=15)
        form.grid_columnconfigure(0, weight=1)

        row = [0]

        def add_label(text):
            ctk.CTkLabel(form, text=text, font=ctk.CTkFont(size=16, weight="bold"), text_color="#1a1a1a").grid(row=row[0], column=0, sticky="w", padx=10, pady=(18, 0))
            row[0] += 1

        def add_entry(placeholder):
            e = ctk.CTkEntry(form, placeholder_text=placeholder, height=40, corner_radius=10, fg_color="#EDF2F7", text_color="#1a1a1a", border_color="#DDE6EE", border_width=2)
            e.grid(row=row[0], column=0, sticky="ew", padx=10, pady=6)
            row[0] += 1
            return e

        add_label("Esemény címe:")
        self.title_entry = add_entry("Pl.: Ünnepi Könyvhét")

        add_label("Alcím:")
        self.header_entry = add_entry("Pl.: Könyvbemutatók és előadások")

        add_label("Dátum (ÉÉÉÉ-HH-NN):")
        self.date_entry = add_entry("2026-05-12")

        add_label("Leírás:")
        self.description_box = ctk.CTkTextbox(form, height=150, corner_radius=12, fg_color="#EDF2F7", border_color="#DDE6EE", border_width=2, text_color="#1a1a1a")
        self.description_box.grid(row=row[0], column=0, sticky="ew", padx=10, pady=6)
        row[0] += 1

        add_label("Esemény képe:")

        self.image_preview_label = ctk.CTkLabel(form, text="", width=180, height=260, fg_color="#E5EAF0", corner_radius=12)
        self.image_preview_label.grid(row=row[0], column=0, pady=(8, 10))
        row[0] += 1

        self.update_cover_preview()

        ctk.CTkButton(form, text="Kép kiválasztása", fg_color="#5a89e8", hover_color="#4f7ad0", corner_radius=10, width=150, command=self.select_image).grid(row=row[0], column=0, sticky="w", padx=10, pady=(5, 0))
        row[0] += 1

        self.image_label = ctk.CTkLabel(form, text="Nincs kiválasztva kép", text_color="#555")
        self.image_label.grid(row=row[0], column=0, sticky="w", padx=10, pady=5)
        row[0] += 1

        ctk.CTkButton(form, text="Esemény hozzáadása", fg_color="#5cb85c", hover_color="#4fae52", height=45, corner_radius=12, font=ctk.CTkFont(size=18, weight="bold"), command=self.save_event).grid(row=row[0], column=0, sticky="ew", padx=10, pady=25)

    def update_cover_preview(self, image_path=None):
        try:
            path = image_path if image_path and os.path.exists(image_path) else self.placeholder_image_path

            if not os.path.exists(path):
                self.image_preview_label.configure(text="Placeholder kép nem található", image=None)
                return

            pil_image = Image.open(path).convert("RGB")
            pil_image.thumbnail((180, 260))

            self.preview_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)

            self.image_preview_label.configure(image=self.preview_image, text="")

        except Exception as e:
            self.image_preview_label.configure(text=f"Kép nem tölthető be:\n{e}", image=None)

    def select_image(self):
        path = filedialog.askopenfilename(title="Válassz képet", filetypes=[("Képek", "*.png;*.jpg;*.jpeg;*.webp")])

        if not path:
            return

        self.selected_image_path = path
        self.image_label.configure(text=os.path.basename(path))
        self.image_saved = False

        self.update_cover_preview(path)

        if self.save_button:
            self.save_button.destroy()

        self.save_button = ctk.CTkButton(self.image_label.master, text="Mentés könyvtárba", fg_color="#5a89e8", hover_color="#4f7ad0", corner_radius=10, width=180, command=self.save_image_to_library)
        self.save_button.grid(row=self.image_label.grid_info()["row"], column=0, sticky="e", padx=10, pady=5)

    def save_image_to_library(self):
        if not self.selected_image_path:
            messagebox.showwarning("Nincs kép", "Először válassz egy képet!")
            return

        local_folder = "assets/images/events"
        java_folder = r"D:\xampp\htdocs\szakdolgozat_api\assets\images\events"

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

    def save_event(self):
        title = self.title_entry.get().strip()
        header = self.header_entry.get().strip()
        date = self.date_entry.get().strip()
        desc = self.description_box.get("1.0", "end-1c").strip()

        if not all([title, header, date, desc]):
            messagebox.showwarning("Hiányzó adatok", "Kérlek töltsd ki az összes mezőt!")
            return

        try:
            entered_date = datetime.datetime.strptime(date, "%Y-%m-%d").date()

            if entered_date.strftime("%Y-%m-%d") != date:
                raise ValueError

            today = datetime.date.today()

            if entered_date <= today:
                messagebox.showwarning("Hibás dátum", "A megadott dátum nem lehet a mai nap vagy annál korábbi!\n""Csak jövőbeli dátum adható meg!")
                return

        except ValueError:
            messagebox.showwarning("Hibás dátumformátum", "A dátumot teljes formátumban kell megadni:\nÉÉÉÉ-HH-NN")
            return

        if not self.selected_image_path:
            messagebox.showwarning("Hiányzó kép", "Eseményt csak akkor tölthetsz fel, ha egy képet kiválasztasz!")
            return

        if not self.image_saved:
            messagebox.showwarning("Kép nincs elmentve", "A képet el kell menteni a könyvtárba mielőtt feltöltöd!")
            return

        picture = os.path.basename(self.selected_image_path)

        ok = self.event_model.add_event(title=title, header=header, description=desc, picture=picture, date=date, library_id=self.admin["library_id"], admin_id=self.admin["id"])

        if ok:
            messagebox.showinfo("Siker", "Esemény sikeresen hozzáadva!")
            self.go_back()
        else:
            messagebox.showerror("Hiba", "Nem sikerült az eseményt hozzáadni!")

    def go_back(self):
        from app.views.admin_event_view import AdminEventView
        self.app.show_frame(AdminEventView, admin=self.admin)