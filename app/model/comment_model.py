from datetime import datetime
from app.model.db import get_connection


class CommentModel:
    def __init__(self):
        self.db = get_connection()

    def get_comments_for_topic(self, topic_id):
        cursor = None
        try:
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    c.id,
                    c.topic_id,
                    c.user_id,
                    c.comment,
                    c.created_at,
                    u.username
                FROM comments c
                JOIN users u ON u.id = c.user_id
                WHERE c.topic_id = %s
                ORDER BY c.created_at DESC
            """, (topic_id,))
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a kommentek betöltésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def add_comment(self, topic_id, user_id, comment_text):
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute("""
                INSERT INTO comments (topic_id, user_id, comment, created_at)
                VALUES (%s, %s, %s, %s)
            """, (topic_id, user_id, comment_text, datetime.now()))
            self.db.commit()
            return True

        except Exception as e:
            print("Hiba a komment hozzáadásánál:", e)
            self.db.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def delete_comment(self, comment_id, user_id):
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute("""
                DELETE FROM comments
                WHERE id = %s AND user_id = %s
            """, (comment_id, user_id))
            self.db.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a komment törlésénél:", e)
            self.db.rollback()
            return False

        finally:
            if cursor:
                cursor.close()