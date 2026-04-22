import bcrypt
from app.model.db import get_connection


class UserModel:
    def __init__(self):
        self.connection = get_connection()

    def get_user_by_id(self, user_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()

        except Exception as e:
            print("Hiba a felhasználó lekérésénél:", e)
            return None

        finally:
            if cursor:
                cursor.close()

    def get_user_by_username(self, username):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            return cursor.fetchone()

        except Exception as e:
            print("Hiba a felhasználó lekérésénél:", e)
            return None

        finally:
            if cursor:
                cursor.close()

    def update_password(self, user_id, new_password):
        cursor = None
        try:
            hashed_pw = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt())
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE users SET password = %s WHERE id = %s",
                (hashed_pw.decode("utf-8"), user_id)
            )
            self.connection.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a jelszó frissítésénél:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()