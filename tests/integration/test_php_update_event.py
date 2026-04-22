def test_php_update_event_invalid_date(http, php_api_base_url, db_connection, clean_tables):
    cursor = db_connection.cursor()

    cursor.execute("""
        INSERT INTO library (name, city, picture)
        VALUES (%s, %s, %s)
    """, ("Lib", "BP", "img.png"))
    lib_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO admins (firstname, lastname, username, email, password, library_id, admin_code)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, ("Admin", "Teszt", "admin", "admin@test.hu", "hash", lib_id, "ABC"))
    admin_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO events (title, header, picture, description, date, library_id, admin_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, ("Esemény", "Header", "img.png", "desc", "2024-01-01", lib_id, admin_id))
    event_id = cursor.lastrowid

    db_connection.commit()
    cursor.close()

    response = http.post(
        f"{php_api_base_url}/update_admin_event.php?test=1",
        data={
            "event_id": event_id,
            "title": "Új cím",
            "header": "Új fejléc",
            "date": "2024/01/01",
            "description": "desc",
            "old_picture": "img.png"
        },
        timeout=10
    )

    body = response.json()

    assert response.status_code == 200
    assert body["success"] is False
    assert "Hibás dátum" in body["message"]