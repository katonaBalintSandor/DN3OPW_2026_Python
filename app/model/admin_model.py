import bcrypt
from app.model.db import get_connection


class AdminModel:
    def __init__(self):
        self.conn = get_connection()

    def authenticate_admin(self, username, password, admin_code):
        cursor = None
        try:
            cursor = self.conn.cursor(dictionary=True)
            query = """
                SELECT id, firstname, lastname, username, email, password, library_id, admin_code
                FROM admins
                WHERE username = %s AND admin_code = %s
                """
            cursor.execute(query, (username, admin_code))
            admin = cursor.fetchone()

            if not admin:
                return None

            stored_hash = admin["password"]
            if isinstance(stored_hash, str):
                stored_hash = stored_hash.encode("utf-8")

            if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
                return admin

            return None

        except Exception as e:
            print("Admin bejelentkezési hiba:", e)
            return None

        finally:
            if cursor:
                cursor.close()