import uuid


def unique_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "lastname": "Teszt",
        "firstname": "Elek",
        "username": f"user_{uid}",
        "email": f"user_{uid}@test.hu",
        "password": "titok123"
    }


def test_php_register_success(http, php_api_base_url, clean_tables):
    data = unique_user()

    response = http.post(
        f"{php_api_base_url}/register.php?test=1",
        data=data,
        timeout=10
    )
    body = response.json()

    assert response.status_code == 200
    assert body["success"] is True
    assert "Sikeres regisztráció" in body["message"]


def test_php_register_duplicate_fails(http, php_api_base_url, clean_tables):
    data = unique_user()

    first = http.post(
        f"{php_api_base_url}/register.php?test=1",
        data=data,
        timeout=10
    )
    assert first.status_code == 200
    assert first.json()["success"] is True

    second = http.post(
        f"{php_api_base_url}/register.php?test=1",
        data=data,
        timeout=10
    )
    body = second.json()

    assert second.status_code == 200
    assert body["success"] is False
    assert "már regisztrálva" in body["message"]