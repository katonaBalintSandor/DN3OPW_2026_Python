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


def test_php_login_wrong_password(http, php_api_base_url, clean_tables):
    data = unique_user()

    register_response = http.post(
        f"{php_api_base_url}/register.php?test=1",
        data=data,
        timeout=10
    )
    assert register_response.status_code == 200
    assert register_response.json()["success"] is True

    login_response = http.post(
        f"{php_api_base_url}/login.php?test=1",
        data={
            "username": data["username"],
            "password": "rosszjelszo"
        },
        timeout=10
    )

    body = login_response.json()

    assert login_response.status_code == 200
    assert body["success"] is False
    assert "Hibás felhasználónév vagy jelszó" in body["message"]