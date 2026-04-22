import bcrypt
from app.model.user_model import UserModel
from app.model.db import get_connection
from tkinter import messagebox

def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

class AuthController:
    def __init__(self):
        self.user_model = UserModel()
        self.connection = get_connection()

    def authenticate(self, username, password):

        user = self.user_model.get_user_by_username(username)
        if user is None:
            return None

        stored_hash = user["password"]

        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
            return None

        return user

    def register(self, lastname, firstname, username, email, password):
        if not self.connection or not self.connection.is_connected():
            messagebox.showerror("Adatbázis hiba", "Nem sikerült kapcsolódni az adatbázishoz!")
            return False

        cursor = self.connection.cursor()

        cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
        existing = cursor.fetchone()
        if existing:
            messagebox.showwarning("Létező felhasználó", "Felhasználónév vagy email cím már regisztrálva van!")
            return False

        hashed_pw = hash_password(password)

        query = """INSERT INTO users (lastname,firstname,username, email, password) VALUES (%s, %s, %s, %s, %s)"""

        values = (lastname, firstname, username, email, hashed_pw)

        try:
            cursor.execute(query, values)
            self.connection.commit()
            messagebox.showinfo("Siker", "Sikeres regisztráció!")
            return True
        except Exception as e:
            print(f"Hiba a regisztrációnál: {e}")
            messagebox.showerror("Hiba", str(e))
            return False
        finally:
            cursor.close()



