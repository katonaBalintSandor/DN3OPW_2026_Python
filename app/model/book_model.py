from datetime import datetime
import mysql.connector
import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.model.db import get_connection


class BookModel:
    def __init__(self, connection=None):
        self.connection = connection or get_connection()

    def get_all_books(self):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, title, author, picture, category, description, release_date, uploaded_by
                FROM books
                ORDER BY title ASC
            """)
            return cursor.fetchall()

        except Exception as e:
            print("Adatbázis hiba:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def get_book_by_id(self, book_id, library_id=None):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, title, author, category, description, release_date, picture, uploaded_by
                FROM books
                WHERE id = %s
            """, (book_id,))
            book = cursor.fetchone()

            if not book:
                return None

            book["quantity"] = 0
            book["library_id"] = library_id

            if library_id is not None:
                cursor.close()
                cursor = self.connection.cursor(dictionary=True)
                cursor.execute("""
                    SELECT quantity
                    FROM library_stock
                    WHERE library_id = %s AND book_id = %s
                """, (library_id, book_id))
                stock = cursor.fetchone()
                book["quantity"] = stock["quantity"] if stock else 0

            return book

        except Exception as e:
            print("Hiba a könyv lekérésénél:", e)
            return None

        finally:
            if cursor:
                cursor.close()

    def get_leased_books_for_user(self, user_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    ol.id AS lease_id,
                    ol.book_id,
                    ol.library_id,
                    ol.leased_date,
                    ol.returned_date,
                    b.title,
                    b.author,
                    b.category,
                    b.picture,
                    l.name AS library_name
                FROM on_lease ol
                JOIN books b ON b.id = ol.book_id
                JOIN library l ON l.id = ol.library_id
                WHERE ol.user_id = %s
                ORDER BY ol.leased_date DESC
            """, (user_id,))
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a kölcsönzött könyvek lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def get_books_by_library(self, library_id, limit=10, offset=0):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    b.id,
                    b.title,
                    b.author,
                    b.picture,
                    b.category,
                    b.uploaded_by,
                    b.description,
                    b.release_date,
                    ls.quantity,
                    ls.library_id
                FROM library_stock ls
                JOIN books b ON b.id = ls.book_id
                WHERE ls.library_id = %s
                ORDER BY b.title ASC
                LIMIT %s OFFSET %s
            """, (library_id, limit, offset))
            return cursor.fetchall()

        except Exception as e:
            print("Hiba a könyvtári könyvek lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def add_book(self, title, author, category, description, release_date, picture, uploaded_by):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO books (title, author, picture, category, uploaded_by, description, release_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (title, author, picture, category, uploaded_by, description, release_date))
            self.connection.commit()
            return True

        except Exception as e:
            print("Hiba a könyv hozzáadásakor:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def get_last_insert_id(self):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT LAST_INSERT_ID()")
            row = cursor.fetchone()
            return row[0] if row else None

        except Exception as e:
            print("Hiba az utolsó ID lekérésénél:", e)
            return None

        finally:
            if cursor:
                cursor.close()

    def add_to_stock(self, book_id, library_id, quantity):
        cursor = None
        try:
            cursor = self.connection.cursor()

            cursor.execute("""
                SELECT id, quantity
                FROM library_stock
                WHERE library_id = %s AND book_id = %s
            """, (library_id, book_id))
            existing = cursor.fetchone()

            if existing:
                cursor.execute("""
                    UPDATE library_stock
                    SET quantity = quantity + %s
                    WHERE library_id = %s AND book_id = %s
                """, (quantity, library_id, book_id))
            else:
                cursor.execute("""
                    INSERT INTO library_stock (library_id, book_id, quantity)
                    VALUES (%s, %s, %s)
                """, (library_id, book_id, quantity))

            self.connection.commit()
            return True

        except Exception as e:
            print("Hiba a mennyiség feltöltésénél:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def update_quantity(self, library_id, book_id, new_quantity):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE library_stock
                SET quantity = %s
                WHERE library_id = %s AND book_id = %s
            """, (new_quantity, library_id, book_id))
            self.connection.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a mennyiség módosításánál:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def lease_book(self, user_id, library_id, book_id):
        conn = None
        cursor = None

        try:
            conn = get_connection()
            if not conn or not conn.is_connected():
                return False

            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT quantity
                FROM library_stock
                WHERE library_id = %s AND book_id = %s
                FOR UPDATE
            """, (library_id, book_id))
            stock = cursor.fetchone()

            if not stock:
                conn.rollback()
                return False

            if int(stock["quantity"]) <= 0:
                conn.rollback()
                return False

            cursor.execute("""
                UPDATE library_stock
                SET quantity = quantity - 1
                WHERE library_id = %s
                  AND book_id = %s
                  AND quantity > 0
            """, (library_id, book_id))

            if cursor.rowcount != 1:
                conn.rollback()
                return False

            cursor.execute("""
                INSERT INTO on_lease (user_id, library_id, book_id, leased_date, returned_date)
                VALUES (%s, %s, %s, %s, NULL)
            """, (user_id, library_id, book_id, datetime.now()))

            conn.commit()
            return True

        except mysql.connector.Error as err:
            print(f"Adatbázis hiba a kölcsönzésnél: {err}")
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False

        except Exception as e:
            print(f"Váratlan hiba a kölcsönzésnél: {e}")
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False

        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def update_book(self, book_id, title, author, category, release_date, description, picture):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE books
                SET title = %s,
                    author = %s,
                    category = %s,
                    release_date = %s,
                    description = %s,
                    picture = %s
                WHERE id = %s
            """, (title, author, category, release_date, description, picture, book_id))
            self.connection.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a könyv adatainak módosításánál:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def update_stock_quantity(self, book_id, library_id, quantity):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE library_stock
                SET quantity = %s
                WHERE book_id = %s AND library_id = %s
            """, (quantity, book_id, library_id))
            self.connection.commit()
            return cursor.rowcount > 0

        except Exception as e:
            print("Hiba a mennyiség módosításánál:", e)
            self.connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()

    def return_book(self, lease_id, book_id, library_id):
        conn = None
        cursor = None

        try:
            conn = get_connection()
            if not conn or not conn.is_connected():
                return False

            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT id
                FROM on_lease
                WHERE id = %s
                  AND returned_date IS NULL
                FOR UPDATE
            """, (lease_id,))
            lease_row = cursor.fetchone()

            if not lease_row:
                conn.rollback()
                return False

            cursor.execute("""
                SELECT quantity
                FROM library_stock
                WHERE library_id = %s AND book_id = %s
                FOR UPDATE
            """, (library_id, book_id))
            stock_row = cursor.fetchone()

            if not stock_row:
                conn.rollback()
                return False

            cursor.execute("""
                UPDATE on_lease
                SET returned_date = %s
                WHERE id = %s
                  AND returned_date IS NULL
            """, (datetime.now(), lease_id))

            if cursor.rowcount != 1:
                conn.rollback()
                return False

            cursor.execute("""
                UPDATE library_stock
                SET quantity = quantity + 1
                WHERE library_id = %s AND book_id = %s
            """, (library_id, book_id))

            if cursor.rowcount != 1:
                conn.rollback()
                return False

            conn.commit()
            return True

        except mysql.connector.Error as err:
            print(f"Adatbázis hiba a visszaadásnál: {err}")
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False

        except Exception as e:
            print(f"Váratlan hiba a visszaadásnál: {e}")
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False

        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def sum_books_in_library(self, library_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT COALESCE(SUM(quantity), 0) AS total
                FROM library_stock
                WHERE library_id = %s
            """, (library_id,))
            result = cursor.fetchone()
            return result["total"] if result else 0

        except Exception as e:
            print("Hiba az összesítésnél:", e)
            return 0

        finally:
            if cursor:
                cursor.close()

    def _user_exists(self, user_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT id
                FROM users
                WHERE id = %s
                LIMIT 1
            """, (user_id,))
            return cursor.fetchone() is not None

        except Exception as e:
            print("Hiba a felhasználó ellenőrzésénél:", e)
            return False

        finally:
            if cursor:
                cursor.close()

    def _get_candidate_books(self):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    b.id,
                    b.title,
                    b.author,
                    b.picture,
                    b.category,
                    b.description,
                    b.release_date,
                    ls.library_id,
                    ls.quantity,
                    COALESCE(tp.topic_count, 0) AS popularity
                FROM library_stock ls
                INNER JOIN books b ON b.id = ls.book_id
                LEFT JOIN (
                    SELECT book_id, COUNT(*) AS topic_count
                    FROM topics
                    GROUP BY book_id
                ) tp ON tp.book_id = b.id
                WHERE ls.quantity > 0
                ORDER BY b.id ASC, ls.quantity DESC
            """)
            rows = cursor.fetchall()

            best_by_book = {}
            for row in rows:
                book_id = int(row["id"])
                quantity = int(row.get("quantity") or 0)

                if book_id not in best_by_book:
                    best_by_book[book_id] = {
                        "id": book_id,
                        "title": row.get("title"),
                        "author": row.get("author"),
                        "picture": row.get("picture"),
                        "category": row.get("category"),
                        "description": row.get("description"),
                        "release_date": row.get("release_date"),
                        "library_id": int(row.get("library_id") or 0),
                        "quantity": quantity,
                        "popularity": int(row.get("popularity") or 0),
                    }
                elif quantity > best_by_book[book_id]["quantity"]:
                    best_by_book[book_id]["library_id"] = int(row.get("library_id") or 0)
                    best_by_book[book_id]["quantity"] = quantity

            return list(best_by_book.values())

        except Exception as e:
            print("Hiba a jelölt könyvek lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def _get_user_history(self, user_id):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)

            leased_book_ids = set()
            rated_book_ids = set()

            cursor.execute("""
                SELECT DISTINCT book_id
                FROM on_lease
                WHERE user_id = %s
            """, (user_id,))
            for row in cursor.fetchall():
                leased_book_ids.add(int(row["book_id"]))

            cursor.execute("""
                SELECT DISTINCT book_id
                FROM topics
                WHERE user_id = %s
            """, (user_id,))
            for row in cursor.fetchall():
                rated_book_ids.add(int(row["book_id"]))

            interacted_book_ids = leased_book_ids.union(rated_book_ids)

            return {
                "leased_book_ids": leased_book_ids,
                "rated_book_ids": rated_book_ids,
                "interacted_book_ids": interacted_book_ids
            }

        except Exception as e:
            print("Hiba a felhasználó előzményeinek lekérésénél:", e)
            return {
                "leased_book_ids": set(),
                "rated_book_ids": set(),
                "interacted_book_ids": set()
            }

        finally:
            if cursor:
                cursor.close()

    def _build_content_dataframe(self):
        books = self._get_candidate_books()
        if not books:
            return pd.DataFrame()

        df = pd.DataFrame(books)

        for col in ["title", "author", "category", "description"]:
            if col not in df.columns:
                df[col] = ""
            df[col] = df[col].fillna("").astype(str)

        df["content_text"] = (
            df["title"] + " " +
            df["author"] + " " +
            df["category"] + " " +
            df["description"]
        )

        return df

    def _get_content_scores(self, user_id, candidate_df):
        try:
            if candidate_df.empty:
                return {}

            history = self._get_user_history(user_id)
            interacted_ids = history["interacted_book_ids"]

            if not interacted_ids:
                return {}

            df = candidate_df.copy()

            vectorizer = TfidfVectorizer(
                stop_words=None,
                ngram_range=(1, 2),
                max_features=5000
            )

            tfidf_matrix = vectorizer.fit_transform(df["content_text"])

            book_id_to_idx = {int(book_id): idx for idx, book_id in enumerate(df["id"].tolist())}
            interacted_indices = [
                book_id_to_idx[book_id]
                for book_id in interacted_ids
                if book_id in book_id_to_idx
            ]

            if not interacted_indices:
                return {}

            user_profile = np.asarray(tfidf_matrix[interacted_indices].mean(axis=0)).reshape(1, -1)
            similarities = cosine_similarity(user_profile, tfidf_matrix).flatten()

            content_scores = {}
            for _, row in df.iterrows():
                book_id = int(row["id"])
                if book_id in interacted_ids:
                    continue
                content_scores[book_id] = float(similarities[book_id_to_idx[book_id]])

            return content_scores

        except Exception as e:
            print("Hiba a pontszám kiszámításnál:", e)
            return {}

    def _build_interaction_dataframe(self):
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    user_id,
                    book_id,
                    COUNT(*) * 1.0 AS strength
                FROM on_lease
                GROUP BY user_id, book_id
            """)
            lease_rows = cursor.fetchall()

            cursor.execute("""
                SELECT
                    user_id,
                    book_id,
                    AVG(COALESCE(rating, 0)) * 1.5 AS strength
                FROM topics
                GROUP BY user_id, book_id
            """)
            topic_rows = cursor.fetchall()

            rows = []

            for row in lease_rows:
                rows.append({
                    "user_id": int(row["user_id"]),
                    "book_id": int(row["book_id"]),
                    "strength": float(row["strength"])
                })

            for row in topic_rows:
                rows.append({
                    "user_id": int(row["user_id"]),
                    "book_id": int(row["book_id"]),
                    "strength": float(row["strength"])
                })

            if not rows:
                return pd.DataFrame(columns=["user_id", "book_id", "strength"])

            df = pd.DataFrame(rows)
            df = df.groupby(["user_id", "book_id"], as_index=False)["strength"].sum()

            return df

        except Exception as e:
            print("Hiba az interakciós adat lekérésénél:", e)
            return pd.DataFrame(columns=["user_id", "book_id", "strength"])

        finally:
            if cursor:
                cursor.close()

    def _get_collaborative_scores(self, user_id):
        try:
            interactions = self._build_interaction_dataframe()
            if interactions.empty:
                return {}

            user_book_matrix = interactions.pivot_table(
                index="user_id",
                columns="book_id",
                values="strength",
                aggfunc="sum",
                fill_value=0.0
            )

            if user_id not in user_book_matrix.index:
                return {}

            similarity_matrix = cosine_similarity(user_book_matrix)
            similarity_df = pd.DataFrame(
                similarity_matrix,
                index=user_book_matrix.index,
                columns=user_book_matrix.index
            )

            similar_users = similarity_df[user_id].drop(labels=[user_id], errors="ignore")
            similar_users = similar_users[similar_users > 0].sort_values(ascending=False)

            if similar_users.empty:
                return {}

            user_seen_books = set(
                interactions[interactions["user_id"] == user_id]["book_id"].astype(int).tolist()
            )

            collaborative_scores = {}

            for other_user_id, sim_score in similar_users.items():
                other_user_books = interactions[interactions["user_id"] == other_user_id]

                for _, row in other_user_books.iterrows():
                    book_id = int(row["book_id"])
                    if book_id in user_seen_books:
                        continue

                    strength = float(row["strength"])
                    collaborative_scores[book_id] = collaborative_scores.get(book_id, 0.0) + (sim_score * strength)

            return collaborative_scores

        except Exception as e:
            print("Hiba a ponszám kiszámításnál:", e)
            return {}

    def _normalize_scores(self, score_dict):
        if not score_dict:
            return {}

        values = list(score_dict.values())
        min_v = min(values)
        max_v = max(values)

        if max_v == min_v:
            return {k: 1.0 for k in score_dict.keys()}

        return {
            k: (v - min_v) / (max_v - min_v)
            for k, v in score_dict.items()
        }

    def _get_fallback_books(self, existing_ids=None, limit=6):
        cursor = None
        existing_ids = set(existing_ids or [])

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    b.id,
                    b.title,
                    b.author,
                    b.picture,
                    b.category,
                    b.description,
                    b.release_date,
                    ls.library_id,
                    ls.quantity,
                    COALESCE(tp.topic_count, 0) AS popularity
                FROM library_stock ls
                INNER JOIN books b ON b.id = ls.book_id
                LEFT JOIN (
                    SELECT book_id, COUNT(*) AS topic_count
                    FROM topics
                    GROUP BY book_id
                ) tp ON tp.book_id = b.id
                WHERE ls.quantity > 0
                ORDER BY tp.topic_count DESC, b.release_date DESC, b.id DESC
            """)
            rows = cursor.fetchall()

            fallback_by_book = {}

            for row in rows:
                book_id = int(row["id"])

                if book_id in existing_ids:
                    continue

                if book_id not in fallback_by_book:
                    fallback_by_book[book_id] = {
                        "id": book_id,
                        "title": row.get("title"),
                        "author": row.get("author"),
                        "picture": row.get("picture"),
                        "category": row.get("category"),
                        "description": row.get("description"),
                        "release_date": row.get("release_date"),
                        "library_id": int(row.get("library_id") or 0),
                        "quantity": int(row.get("quantity") or 0),
                        "_score": 0.0
                    }
                else:
                    if int(row.get("quantity") or 0) > int(fallback_by_book[book_id]["quantity"]):
                        fallback_by_book[book_id]["library_id"] = int(row.get("library_id") or 0)
                        fallback_by_book[book_id]["quantity"] = int(row.get("quantity") or 0)

            return list(fallback_by_book.values())[:limit]

        except Exception as e:
            print("Hiba a fallback könyvek lekérésénél:", e)
            return []

        finally:
            if cursor:
                cursor.close()

    def get_recommendations_for_user(self, user_id, limit=6):
        try:
            limit = min(int(limit), 6) if limit else 6

            if not self._user_exists(user_id):
                return []

            candidate_books = self._get_candidate_books()
            if not candidate_books:
                return self._get_fallback_books(existing_ids=[], limit=limit)

            candidate_df = self._build_content_dataframe()
            history = self._get_user_history(user_id)
            interacted_ids = history["interacted_book_ids"]

            collaborative_scores = self._get_collaborative_scores(user_id)
            content_scores = self._get_content_scores(user_id, candidate_df)

            collaborative_scores = self._normalize_scores(collaborative_scores)
            content_scores = self._normalize_scores(content_scores)

            final_scored_books = []

            for book in candidate_books:
                book_id = int(book["id"])

                if book_id in interacted_ids:
                    continue

                collab = collaborative_scores.get(book_id, 0.0)
                content = content_scores.get(book_id, 0.0)

                final_score = (0.60 * collab) + (0.40 * content)

                quantity_boost = min(int(book.get("quantity") or 0), 10) / 100.0
                popularity_boost = min(int(book.get("popularity") or 0), 20) / 200.0

                final_score += quantity_boost + popularity_boost

                final_scored_books.append({
                    "id": book_id,
                    "title": book.get("title"),
                    "author": book.get("author"),
                    "picture": book.get("picture"),
                    "category": book.get("category"),
                    "description": book.get("description"),
                    "release_date": book.get("release_date"),
                    "library_id": int(book.get("library_id") or 0),
                    "quantity": int(book.get("quantity") or 0),
                    "_score": float(final_score)
                })

            final_scored_books.sort(
                key=lambda x: (x["_score"], str(x.get("release_date") or ""), x["id"]),
                reverse=True
            )

            recommendations = final_scored_books[:limit]

            if len(recommendations) < limit:
                recommended_ids = [int(book["id"]) for book in recommendations]
                excluded_ids = set(recommended_ids).union(interacted_ids)

                fallback_books = self._get_fallback_books(
                    existing_ids=excluded_ids,
                    limit=(limit - len(recommendations))
                )

                existing_ids_set = set(recommended_ids)
                for fallback_book in fallback_books:
                    fallback_id = int(fallback_book["id"])
                    if fallback_id not in existing_ids_set and fallback_id not in interacted_ids:
                        recommendations.append(fallback_book)
                        existing_ids_set.add(fallback_id)

            result = []
            for book in recommendations[:limit]:
                result.append({
                    "id": int(book["id"]),
                    "title": book.get("title"),
                    "author": book.get("author"),
                    "picture": book.get("picture"),
                    "category": book.get("category"),
                    "description": book.get("description"),
                    "release_date": book.get("release_date"),
                    "library_id": int(book.get("library_id") or 0),
                    "quantity": int(book.get("quantity") or 0)
                })

            return result

        except Exception as e:
            print("Hiba az ajánlások betöltésénél:", e)
            return self._get_fallback_books(existing_ids=[], limit=6)

    def close_connection(self):
        try:
            if self.connection and self.connection.is_connected():
                self.connection.close()
        except Exception:
            pass