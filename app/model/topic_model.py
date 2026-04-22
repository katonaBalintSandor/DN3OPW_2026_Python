from app.model.db import get_connection


class TopicModel:
    def __init__(self):
        self.db = get_connection()

    def get_all_topics(self):
        cursor = None
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    t.id,
                    t.topic,
                    t.description,
                    t.rating,
                    t.book_id,
                    t.user_id,
                    b.title AS book_title,
                    b.picture AS book_picture,
                    b.category,
                    u.firstname AS user_firstname,
                    u.lastname AS user_lastname,
                    u.username
                FROM topics t
                JOIN books b ON t.book_id = b.id
                JOIN users u ON t.user_id = u.id
                ORDER BY t.id DESC
            """)
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a témák lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def add_topic(self, topic, description, rating, book_id, user_id):
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute("""
                INSERT INTO topics (topic, description, rating, book_id, user_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (topic, description, rating, book_id, user_id))
            self.db.commit()
            return cursor.lastrowid

        except Exception as e:
            print("Hiba a téma hozzáadásánál:", e)
            self.db.rollback()
            return None

        finally:
            if cursor:
                cursor.close()

    def get_topic_by_id(self, topic_id):
        cursor = None
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    t.*,
                    u.firstname AS user_firstname,
                    u.lastname AS user_lastname,
                    u.username,
                    b.title AS book_title,
                    b.author,
                    b.picture AS book_picture
                FROM topics t
                JOIN users u ON u.id = t.user_id
                JOIN books b ON b.id = t.book_id
                WHERE t.id = %s
            """, (topic_id,))
            return cursor.fetchone()

        except Exception as e:
            print("Hiba a téma betöltésekor:", e)
            return None

        finally:
            if cursor:
                cursor.close()

    def get_comments_by_topic_id(self, topic_id):
        cursor = None
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    c.id,
                    c.topic_id,
                    c.user_id,
                    c.comment AS comment_text,
                    c.created_at,
                    u.firstname AS user_firstname,
                    u.lastname AS user_lastname,
                    u.username
                FROM comments c
                JOIN users u ON u.id = c.user_id
                WHERE c.topic_id = %s
                ORDER BY c.created_at DESC
            """, (topic_id,))
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a kommentek betöltésekor:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def delete_comment(self, comment_id):
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute("DELETE FROM comments WHERE id = %s", (comment_id,))
            self.db.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a komment törlésekor:", e)
            self.db.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def delete_topic_if_owner(self, topic_id, user_id):
        check_cursor = None
        delete_cursor = None
        try:
            check_cursor = self.db.cursor(dictionary=True)
            check_cursor.execute("SELECT user_id FROM topics WHERE id = %s", (topic_id,))
            topic = check_cursor.fetchone()

            if not topic:
                return False

            if topic["user_id"] != user_id:
                return False

            delete_cursor = self.db.cursor()
            delete_cursor.execute("DELETE FROM comments WHERE topic_id = %s", (topic_id,))
            delete_cursor.execute("DELETE FROM topics WHERE id = %s", (topic_id,))

            success = delete_cursor.rowcount > 0
            self.db.commit()
            return success

        except Exception as e:
            print("Hiba a téma törlésekor:", e)
            self.db.rollback()
            return False

        finally:
            if check_cursor:
                check_cursor.close()
            if delete_cursor:
                delete_cursor.close()