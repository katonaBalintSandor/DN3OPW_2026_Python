from app.model.db import get_connection


class LibraryModel:
    def __init__(self):
        self.connection = get_connection()

    def get_all_libraries(self):
        cursor = None
        try:
            if not self.connection or not self.connection.is_connected():
                return []

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, name, city, picture FROM library ORDER BY name ASC")
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a könyvtárak lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def get_library_by_id(self, library_id):
        cursor = None
        try:
            if not self.connection or not self.connection.is_connected():
                return None

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, name, city, picture FROM library WHERE id = %s", (library_id,))
            return cursor.fetchone()

        except Exception as e:
            print("Hiba a könyvtár lekérésénél:", e)
            return None

        finally:
            if cursor:
                cursor.close()