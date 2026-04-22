def test_php_lease_book_one_success_one_fail(http, php_api_base_url, db_connection, clean_tables):
    cursor = db_connection.cursor()

    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Teszt", "User", "lease_user", "lease@test.hu", "hash"))
    user_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO library (name, city, picture)
        VALUES (%s, %s, %s)
    """, ("Lib", "BP", "img.png"))
    library_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO books (title, author, picture, category, uploaded_by, description, release_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, ("Book", "Author", "b.png", "cat", 1, "desc", "2024-01-01"))
    book_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO library_stock (library_id, book_id, quantity)
        VALUES (%s, %s, %s)
    """, (library_id, book_id, 1))

    db_connection.commit()
    cursor.close()

    payload = {
        "user_id": user_id,
        "library_id": library_id,
        "book_id": book_id
    }

    first = http.post(
        f"{php_api_base_url}/lease_book.php?test=1",
        data=payload,
        timeout=10
    )
    second = http.post(
        f"{php_api_base_url}/lease_book.php?test=1",
        data=payload,
        timeout=10
    )

    first_body = first.json()
    second_body = second.json()

    assert first.status_code == 200
    assert second.status_code == 200
    assert first_body["success"] is True
    assert second_body["success"] is False

    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT quantity
        FROM library_stock
        WHERE library_id = %s AND book_id = %s
    """, (library_id, book_id))
    quantity = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM on_lease
        WHERE user_id = %s AND library_id = %s AND book_id = %s
    """, (user_id, library_id, book_id))
    lease_count = cursor.fetchone()[0]
    cursor.close()

    assert quantity == 0
    assert lease_count == 1