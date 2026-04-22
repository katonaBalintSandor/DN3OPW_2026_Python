import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

from app.model.book_model import BookModel
from app.model.topic_model import TopicModel
from app.model.comment_model import CommentModel


class TopicDetailsView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None, topic=None):
        super().__init__(master, fg_color="#F4F6F8")

        self.app = app_reference
        self.user = user
        self.topic = topic

        self.book_model = BookModel()
        self.topic_model = TopicModel()
        self.comment_model = CommentModel()

        self.book = self.book_model.get_book_by_id(topic["book_id"])
        self.comments = self.comment_model.get_comments_for_topic(topic["id"])

        self.page_size = 10
        self.current_page = 1

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=16, height=80)
        header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Téma részletek", font=ctk.CTkFont(size=30, weight="bold"), text_color="#1A1A1A").grid(row=0, column=0, padx=20, pady=20, sticky="w")

        button_frame = ctk.CTkFrame(header, fg_color="transparent")
        button_frame.grid(row=0, column=1, padx=20, pady=20)

        if self.topic["user_id"] == self.user["id"]:
            ctk.CTkButton(button_frame, text="Téma törlése", fg_color="#E25C5C", hover_color="#C94A4A", width=150, height=38, corner_radius=10, command=self.delete_topic_popup).pack(side="left", padx=(0, 10))

        ctk.CTkButton(button_frame, text="Vissza", fg_color="#5A8DF0", hover_color="#4476D6", width=130, height=38, corner_radius=10, command=self.go_back).pack(side="left")

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=2)

        left_panel = ctk.CTkFrame(main, fg_color="#FFFFFF", corner_radius=18)
        left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left_panel, text="Téma adatai", font=ctk.CTkFont(size=22, weight="bold"), text_color="#111111").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        image_dir = "assets/images/books"
        filename = self.book.get("picture") or ""
        image_path = os.path.join(image_dir, filename)

        if not os.path.exists(image_path):
            image_path = "assets/images/placeholders/book.png"

        try:
            img = Image.open(image_path)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(130, 185))

            image_label = ctk.CTkLabel(left_panel, text="", image=ctk_img)
            image_label.image = ctk_img
            image_label.grid(row=1, column=0, padx=20, pady=10)
        except Exception as e:
            print("Image load error:", e)
            ctk.CTkLabel(left_panel, text="Nincs borítókép", font=ctk.CTkFont(size=15), text_color="#777777").grid(row=1, column=0, padx=20, pady=20)

        details = (
            f"Könyv:\n{self.book.get('title', 'Ismeretlen')}\n\n"
            f"Értékelés:\n{self.topic.get('rating', '?')}/5\n\n"
            f"Szerző:\n{self.topic.get('username', 'Ismeretlen')}\n\n"
            f"Téma:\n{self.topic.get('topic', '')}"
        )

        ctk.CTkLabel(left_panel, text=details, justify="left", anchor="w", font=ctk.CTkFont(size=15), text_color="#1A1A1A", wraplength=350).grid(row=2, column=0, padx=20, pady=(10, 20), sticky="w")

        right_panel = ctk.CTkFrame(main, fg_color="#FFFFFF", corner_radius=18)
        right_panel.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        comments_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        comments_header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        comments_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(comments_header, text="Hozzászólások", font=ctk.CTkFont(size=24, weight="bold"), text_color="#111111").grid(row=0, column=0, sticky="w")

        ctk.CTkButton(comments_header, text="Új hozzászólás", fg_color="#5A8DF0", hover_color="#4476D6", width=150, height=38, corner_radius=10, command=self.add_comment_popup).grid(row=0, column=1, padx=(10, 0))

        self.comment_list = ctk.CTkScrollableFrame(right_panel, fg_color="#F8F9FA", corner_radius=14)
        self.comment_list.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.comment_list.grid_columnconfigure(0, weight=1)

        pagination = ctk.CTkFrame(right_panel, fg_color="#E8EEF3", corner_radius=12)
        pagination.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        pagination.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pagination, text="Elemek:", text_color="#1a1a1a", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=10)

        self.page_size_select = ctk.CTkOptionMenu(pagination, values=["10", "15", "20"], fg_color="#5a89e8", button_color="#4f7ad0", command=self.change_page_size)
        self.page_size_select.grid(row=0, column=1, sticky="w")
        self.page_size_select.set("10")

        self.prev_btn = ctk.CTkButton(pagination, text="Előző", fg_color="#5a89e8", hover_color="#4f7ad0", width=100, command=self.prev_page)
        self.prev_btn.grid(row=0, column=2, padx=5)

        self.next_btn = ctk.CTkButton(pagination, text="Következő", fg_color="#5a89e8", hover_color="#4f7ad0", width=120, command=self.next_page)
        self.next_btn.grid(row=0, column=3, padx=5)

        self.page_label = ctk.CTkLabel(pagination, text="1 / 1", font=ctk.CTkFont(size=14, weight="bold"), text_color="#1a1a1a")
        self.page_label.grid(row=0, column=4, padx=10)

        self.render_comments()

    def render_comments(self):
        for w in self.comment_list.winfo_children():
            w.destroy()

        total = len(self.comments)
        pages = max(1, (total + self.page_size - 1) // self.page_size)

        if self.current_page > pages:
            self.current_page = pages

        self.page_label.configure(text=f"{self.current_page} / {pages}")
        self.prev_btn.configure(state="normal" if self.current_page > 1 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < pages else "disabled")

        start = (self.current_page - 1) * self.page_size
        end = start + self.page_size
        page_comments = self.comments[start:end]

        if not page_comments:
            ctk.CTkLabel(self.comment_list, text="Ehhez a témához még nincs hozzászólás.", font=ctk.CTkFont(size=15), text_color="#666666").grid(row=0, column=0, padx=15, pady=15, sticky="w")
            return

        for i, c in enumerate(page_comments):
            card = ctk.CTkFrame(self.comment_list, fg_color="#FFFFFF", corner_radius=14, border_width=1, border_color="#D9DEE5")
            card.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
            card.grid_columnconfigure(0, weight=1)

            text = f"{c['username']} • {c['created_at']}\n\n{c['comment']}"

            ctk.CTkLabel(card, text=text, anchor="w", justify="left", wraplength=650, font=ctk.CTkFont(size=14), text_color="#333333").grid(row=0, column=0, padx=15, pady=15, sticky="ew")

            if c["user_id"] == self.user["id"]:
                ctk.CTkButton(card, text="Törlés", fg_color="#E25C5C", hover_color="#C94A4A", width=120, corner_radius=10, command=lambda cid=c["id"]: self.delete_own_comment(cid)).grid(row=0, column=1, padx=15, pady=15, sticky="e")

    def change_page_size(self, value):
        self.page_size = int(value)
        self.current_page = 1
        self.render_comments()

    def next_page(self):
        total = len(self.comments)
        pages = max(1, (total + self.page_size - 1) // self.page_size)
        if self.current_page < pages:
            self.current_page += 1
            self.render_comments()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.render_comments()

    def create_profile_style_popup(self, w, h, title):
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.geometry(f"{w}x{h}")
        popup.configure(fg_color="#F2F2F2")
        popup.grab_set()
        self.center_popup(popup, w, h)
        return popup

    def delete_topic_popup(self):
        popup = self.create_profile_style_popup(420, 260, "Téma törlése")

        ctk.CTkLabel(popup, text="Biztosan törlöd a témát?\nMinden hozzászólás is törlődik!", font=ctk.CTkFont(size=18, weight="bold"), text_color="#222").pack(pady=(20, 10))

        frame = ctk.CTkFrame(popup, fg_color="#F2F2F2")
        frame.pack(pady=10)

        ctk.CTkButton(frame, text="Mégse", fg_color="#A0A0A0", hover_color="#8A8A8A", width=120, corner_radius=10, command=popup.destroy).grid(row=0, column=0, padx=10)

        ctk.CTkButton(frame, text="Törlés", fg_color="#E25C5C", hover_color="#C94A4A", width=120, corner_radius=10, command=lambda: self.delete_topic(popup)).grid(row=0, column=1, padx=10)

    def delete_topic(self, popup):
        popup.destroy()

        success = self.topic_model.delete_topic_if_owner(
            self.topic["id"],
            self.user["id"]
        )

        if success:
            messagebox.showinfo("Siker", "A téma és a hozzászólások törölve lettek!")
            from app.views.community_view import CommunityView
            self.app.show_frame(CommunityView, user=self.user)
        else:
            messagebox.showerror("Hiba", "Nem sikerült törölni a témát, vagy nincs jogosultságod hozzá.")

    def delete_own_comment(self, comment_id):
        confirm = messagebox.askyesno("Megerősítés", "Biztosan törölni szeretnéd ezt a hozzászólást?")
        if not confirm:
            return

        success = self.comment_model.delete_comment(comment_id, self.user["id"])

        if success:
            messagebox.showinfo("Siker", "A hozzászólás törölve lett.")
            self.comments = self.comment_model.get_comments_for_topic(self.topic["id"])
            total_pages = max(1, (len(self.comments) + self.page_size - 1) // self.page_size)
            if self.current_page > total_pages:
                self.current_page = total_pages
            self.render_comments()
        else:
            messagebox.showerror("Hiba", "Nem sikerült törölni a hozzászólást.")

    def add_comment_popup(self):
        popup = self.create_profile_style_popup(480, 360, "Új hozzászólás")

        ctk.CTkLabel(popup, text="Írd le a véleményed:", font=ctk.CTkFont(size=18, weight="bold"), text_color="#222").pack(pady=10)

        comment_entry = ctk.CTkTextbox(popup, height=160, corner_radius=10)
        comment_entry.pack(pady=10, padx=20, fill="x")

        def save():
            text = comment_entry.get("1.0", "end").strip()
            if not text:
                messagebox.showwarning("Hiba", "A hozzászólás nem lehet üres!")
                return

            if self.comment_model.add_comment(self.topic["id"], self.user["id"], text):
                popup.destroy()
                self.comments = self.comment_model.get_comments_for_topic(self.topic["id"])
                total_pages = max(1, (len(self.comments) + self.page_size - 1) // self.page_size)
                self.current_page = total_pages
                self.render_comments()
            else:
                messagebox.showerror("Hiba", "Nem sikerült menteni a hozzászólást.")

        ctk.CTkButton(popup, text="Mentés", fg_color="#4CAF50", hover_color="#3C943F", width=140, corner_radius=12, command=save).pack(pady=10)

        ctk.CTkButton(popup, text="Mégse", fg_color="#E25C5C", hover_color="#C94A4A", width=140, corner_radius=12, command=popup.destroy).pack(pady=5)

    def center_popup(self, popup, w, h):
        popup.update_idletasks()
        x = self.winfo_rootx() + self.winfo_width() // 2 - w // 2
        y = self.winfo_rooty() + self.winfo_height() // 2 - h // 2
        popup.geometry(f"{w}x{h}+{x}+{y}")

    def go_back(self):
        from app.views.community_view import CommunityView
        self.app.show_frame(CommunityView, user=self.user)