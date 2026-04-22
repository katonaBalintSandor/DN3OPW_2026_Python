from app.model.book_model import BookModel


def _insert_user(cursor, username, email):
    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Teszt", "User", username, email, "hash"))
    return cursor.lastrowid


def _insert_library(cursor, name):
    cursor.execute("""
        INSERT INTO library (name, city, picture)
        VALUES (%s, %s, %s)
    """, (name, "Budapest", "lib.png"))
    return cursor.lastrowid


def _insert_book(cursor, i):
    cursor.execute("""
        INSERT INTO books (title, author, picture, category, uploaded_by, description, release_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        f"Book {i}",
        f"Author {i}",
        f"book{i}.png",
        "regeny",
        1,
        f"Description {i}",
        f"2024-01-{(i % 28) + 1:02d}"
    ))
    return cursor.lastrowid


def test_db_seen_books_not_returned(db_connection, clean_tables):
    cursor = db_connection.cursor()

    user_id = _insert_user(cursor, "reco1", "reco1@test.hu")
    library_id = _insert_library(cursor, "Reco Library")

    book_ids = []
    for i in range(1, 4):
        book_id = _insert_book(cursor, i)
        book_ids.append(book_id)

        cursor.execute("""
            INSERT INTO library_stock (library_id, book_id, quantity)
            VALUES (%s, %s, %s)
        """, (library_id, book_id, 3))

    # a user már látta az első könyvet
    cursor.execute("""
        INSERT INTO on_lease (user_id, library_id, book_id, leased_date, returned_date)
        VALUES (%s, %s, %s, NOW(), NULL)
    """, (user_id, library_id, book_ids[0]))

    db_connection.commit()
    cursor.close()

    model = BookModel()
    model.connection = db_connection

    result = model.get_recommendations_for_user(user_id, limit=6)
    result_ids = [book["id"] for book in result]

    assert book_ids[0] not in result_ids


def test_db_new_user_gets_fallback(db_connection, clean_tables):
    cursor = db_connection.cursor()

    user_id = _insert_user(cursor, "reco2", "reco2@test.hu")
    library_id = _insert_library(cursor, "Fallback Library")

    for i in range(1, 4):
        book_id = _insert_book(cursor, i)
        cursor.execute("""
            INSERT INTO library_stock (library_id, book_id, quantity)
            VALUES (%s, %s, %s)
        """, (library_id, book_id, 2))

    db_connection.commit()
    cursor.close()

    model = BookModel()
    model.connection = db_connection

    result = model.get_recommendations_for_user(user_id, limit=6)

    assert isinstance(result, list)
    assert len(result) > 0
    assert len(result) <= 6


def test_db_recommendations_return_max_6(db_connection, clean_tables):
    cursor = db_connection.cursor()

    user_id = _insert_user(cursor, "reco3", "reco3@test.hu")
    library_id = _insert_library(cursor, "MaxSix Library")

    for i in range(1, 10):
        book_id = _insert_book(cursor, i)
        cursor.execute("""
            INSERT INTO library_stock (library_id, book_id, quantity)
            VALUES (%s, %s, %s)
        """, (library_id, book_id, 5))

    db_connection.commit()
    cursor.close()

    model = BookModel()
    model.connection = db_connection

    result = model.get_recommendations_for_user(user_id, limit=10)

    assert isinstance(result, list)
    assert len(result) == 6