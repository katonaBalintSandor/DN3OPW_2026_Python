import mysql.connector
from app.model.db import get_connection


class EventModel:
    def __init__(self):
        self.connection = get_connection()

    def add_event(self, title, header, picture, description, date, library_id, admin_id):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO events (title, header, picture, description, date, library_id, admin_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (title, header, picture, description, date, library_id, admin_id))
            self.connection.commit()
            return True

        except mysql.connector.Error as err:
            print(f"Hiba az esemény hozzáadásánál: {err}")
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def update_event(self, event_id, title, header, description, date, picture=None):
        cursor = None
        try:
            cursor = self.connection.cursor()

            if picture:
                cursor.execute("""
                    UPDATE events
                    SET title = %s, header = %s, description = %s, date = %s, picture = %s
                    WHERE id = %s
                """, (title, header, description, date, picture, event_id))
            else:
                cursor.execute("""
                    UPDATE events
                    SET title = %s, header = %s, description = %s, date = %s
                    WHERE id = %s
                """, (title, header, description, date, event_id))

            self.connection.commit()
            return cursor.rowcount > 0

        except mysql.connector.Error as err:
            print(f"Hiba az esemény frissítésekor: {err}")
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def delete_event(self, event_id):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM events WHERE id = %s", (event_id,))
            self.connection.commit()
            return cursor.rowcount > 0

        except mysql.connector.Error as err:
            print(f"Hiba az esemény törlésénél: {err}")
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def get_events_by_admin(self, admin_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    e.*,
                    l.name AS library_name,
                    a.username AS admin_username
                FROM events e
                JOIN library l ON l.id = e.library_id
                JOIN admins a ON a.id = e.admin_id
                WHERE e.admin_id = %s
                ORDER BY e.date DESC
            """, (admin_id,))
            return cursor.fetchall()

        except mysql.connector.Error as err:
            print(f"Hiba az események lekérdezésekor: {err}")
            return []

        finally:
            if cursor:
                cursor.close()

    def get_all_events(self):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    e.*,
                    l.name AS library_name,
                    a.username AS admin_username
                FROM events e
                JOIN library l ON l.id = e.library_id
                JOIN admins a ON a.id = e.admin_id
                ORDER BY e.date DESC
            """)
            return cursor.fetchall()

        except mysql.connector.Error as err:
            print(f"Hiba az események lekérdezésekor: {err}")
            return []

        finally:
            if cursor:
                cursor.close()