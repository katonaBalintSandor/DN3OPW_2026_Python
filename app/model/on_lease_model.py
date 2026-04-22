import mysql.connector
from app.model.db import get_connection


class OnLeaseModel:
    def __init__(self):
        self.conn = get_connection()

    def get_leases_by_library(self, library_id):
        cursor = None
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    ol.id AS lease_id,
                    ol.book_id,
                    ol.leased_date,
                    ol.returned_date,
                    b.title,
                    b.author,
                    b.category,
                    b.picture,
                    u.username
                FROM on_lease ol
                JOIN books b ON ol.book_id = b.id
                JOIN users u ON ol.user_id = u.id
                WHERE ol.library_id = %s
                  AND ol.returned_date IS NULL
                ORDER BY ol.leased_date DESC
            """, (library_id,))
            return cursor.fetchall()

        except mysql.connector.Error as e:
            print("SQL hiba:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def mark_as_returned(self, lease_id):
        cursor = None
        try:
            cursor = self.conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT library_id, book_id
                FROM on_lease
                WHERE id = %s AND returned_date IS NULL
                FOR UPDATE
            """, (lease_id,))
            lease = cursor.fetchone()

            if not lease:
                self.conn.rollback()
                return False

            cursor.execute("""
                UPDATE on_lease
                SET returned_date = NOW()
                WHERE id = %s
            """, (lease_id,))

            cursor.execute("""
                UPDATE library_stock
                SET quantity = quantity + 1
                WHERE library_id = %s AND book_id = %s
            """, (lease["library_id"], lease["book_id"]))

            self.conn.commit()
            return True

        except mysql.connector.Error as e:
            print("SQL hiba:", e)
            self.conn.rollback()
            return False

        finally:
            if cursor:
                cursor.close()