import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import os

from app.model.topic_model import TopicModel


class AdminTopicDetailsView(ctk.CTkFrame):
    def __init__(self, master, app_reference=None, user=None, topic=None):
        super().__init__(master, fg_color="#F4F6F8")

        self.app = app_reference
        self.user = user
        self.topic = topic
        self.topic_model = TopicModel()

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=16, height=80)
        header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Admin – Téma részletek",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#1A1A1A"
        ).grid(row=0, column=0, padx=20, pady=20, sticky="w")

        button_frame = ctk.CTkFrame(header, fg_color="transparent")
        button_frame.grid(row=0, column=1, padx=20, pady=20, sticky="e")

        ctk.CTkButton(button_frame, text="Téma törlése", fg_color="#D9534F", hover_color="#C9302C", text_color="white", width=140, height=40, corner_radius=12, command=self.delete_topic).grid(row=0, column=0, padx=(0, 10))

        ctk.CTkButton(button_frame, text="Vissza", fg_color="#4F7DF3", hover_color="#3D68D8", text_color="white", width=130, height=40, corner_radius=12, command=self.go_back).grid(row=0, column=1)

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=2)

        left_panel = ctk.CTkFrame(main, fg_color="#FFFFFF", corner_radius=18)
        left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left_panel, text="Téma adatai", font=ctk.CTkFont(size=22, weight="bold"), text_color="#111111").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        self.load_book_image(left_panel)

        topic_text = (
            f"Könyv:\n{self.topic.get('book_title', 'Ismeretlen')}\n\n"
            f"Értékelés:\n{self.topic.get('rating', '?')}/5\n\n"
            f"Szerző:\n{self.topic.get('user_firstname', 'Ismeretlen')} {self.topic.get('user_lastname', '')}\n\n"
            f"Téma:\n{self.topic.get('topic', '')}\n\n"
            f"Leírás:\n{self.topic.get('description', '')}"
        )

        ctk.CTkLabel(left_panel, text=topic_text, justify="left", anchor="w", wraplength=350, font=ctk.CTkFont(size=16), text_color="#222222").grid(row=2, column=0, padx=20, pady=(10, 20), sticky="ew")

        right_panel = ctk.CTkFrame(main, fg_color="#FFFFFF", corner_radius=18)
        right_panel.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right_panel, text="Hozzászólások", font=ctk.CTkFont(size=24, weight="bold"), text_color="#111111").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        self.comments_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="#F8F9FA", corner_radius=14)
        self.comments_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.comments_scroll.grid_columnconfigure(0, weight=1)

        self.load_comments()

    def load_book_image(self, parent):
        image_dir = "assets/images/books"
        filename = self.topic.get("book_picture") or ""
        image_path = os.path.join(image_dir, filename)

        if not filename or not os.path.exists(image_path):
            ctk.CTkLabel(parent, text="Nincs borítókép", font=ctk.CTkFont(size=15), text_color="#777777"    ).grid(row=1, column=0, padx=20, pady=20)
            return

        try:
            img = Image.open(image_path)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(130, 185))

            image_label = ctk.CTkLabel(parent, image=ctk_img, text="")
            image_label.image = ctk_img
            image_label.grid(row=1, column=0, padx=20, pady=10)

        except Exception:
            ctk.CTkLabel(parent, text="Hiba a borítókép betöltésekor", font=ctk.CTkFont(size=15), text_color="#777777").grid(row=1, column=0, padx=20, pady=20)

    def go_back(self):
        from app.views.admin_community_view import AdminCommunityView
        self.app.show_frame(AdminCommunityView, user=self.user)

    def load_comments(self):
        for widget in self.comments_scroll.winfo_children():
            widget.destroy()

        comments = self.topic_model.get_comments_by_topic_id(self.topic["id"])

        if not comments:
            ctk.CTkLabel(self.comments_scroll, text="Ehhez a témához még nincs hozzászólás.", font=ctk.CTkFont(size=15), text_color="#666666").grid(row=0, column=0, padx=15, pady=15, sticky="w")
            return

        for i, comment in enumerate(comments):
            self.create_comment_card(comment, i)

    def create_comment_card(self, comment, index):
        card = ctk.CTkFrame(self.comments_scroll, fg_color="#FFFFFF", corner_radius=14, border_width=1, border_color="#D9DEE5")
        card.grid(row=index, column=0, padx=10, pady=10, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        author_name = f"{comment.get('user_firstname', 'Ismeretlen')} {comment.get('user_lastname', '')}"

        ctk.CTkLabel(card, text=author_name, font=ctk.CTkFont(size=16, weight="bold"), text_color="#1F1F1F").grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        ctk.CTkLabel(card, text=comment.get("comment_text", ""), justify="left", anchor="w", wraplength=600, font=ctk.CTkFont(size=14), text_color="#333333").grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        ctk.CTkButton(card, text="Törlés", fg_color="#D9534F", hover_color="#C9302C", text_color="white", width=120, height=36, corner_radius=10, command=lambda cid=comment["id"]: self.delete_comment(cid)).grid(row=0, column=1, rowspan=2, padx=15, pady=15)

    def delete_comment(self, comment_id):
        confirm = messagebox.askyesno("Megerősítés", "Biztosan törölni szeretnéd ezt a hozzászólást?")
        if not confirm:
            return

        success = self.topic_model.delete_comment(comment_id)

        if success:
            messagebox.showinfo("Siker", "A hozzászólás törölve lett.")
            self.load_comments()
        else:
            messagebox.showerror("Hiba", "Nem sikerült törölni a hozzászólást.")

    def delete_topic(self):
        confirm = messagebox.askyesno("Téma törlése", "Biztosan törölni szeretnéd ezt a témát?\n\nAz összes hozzászólás is törlődni fog.")
        if not confirm:
            return

        success = self.topic_model.delete_topic(self.topic["id"])

        if success:
            messagebox.showinfo("Siker", "A téma és a hozzászólások törölve lettek.")
            self.go_back()
        else:
            messagebox.showerror("Hiba", "Nem sikerült törölni a témát.")