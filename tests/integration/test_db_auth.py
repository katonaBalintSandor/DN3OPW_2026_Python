import bcrypt
from unittest.mock import patch

from app.controllers.auth_controller import AuthController


def test_db_authenticate_success(db_connection, clean_tables):
    hashed = bcrypt.hashpw("titok123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    cursor = db_connection.cursor()
    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Teszt", "Elek", "anna", "anna@test.hu", hashed))
    db_connection.commit()
    cursor.close()

    controller = AuthController()
    controller.connection = db_connection
    controller.user_model.connection = db_connection

    user = controller.authenticate("anna", "titok123")

    assert user is not None
    assert user["username"] == "anna"


def test_db_authenticate_wrong_password_returns_none(db_connection, clean_tables):
    hashed = bcrypt.hashpw("titok123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    cursor = db_connection.cursor()
    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Teszt", "Elek", "anna", "anna@test.hu", hashed))
    db_connection.commit()
    cursor.close()

    controller = AuthController()
    controller.connection = db_connection
    controller.user_model.connection = db_connection

    user = controller.authenticate("anna", "rosszjelszo")

    assert user is None


def test_db_register_inserts_new_user(db_connection, clean_tables):
    controller = AuthController()
    controller.connection = db_connection
    controller.user_model.connection = db_connection

    with patch("app.controllers.auth_controller.messagebox.showinfo"), \
         patch("app.controllers.auth_controller.messagebox.showwarning"), \
         patch("app.controllers.auth_controller.messagebox.showerror"):

        result = controller.register(
            "Teszt",
            "Elek",
            "ujuser",
            "ujuser@test.hu",
            "titok123"
        )

    assert result is True

    cursor = db_connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", ("ujuser",))
    row = cursor.fetchone()
    cursor.close()

    assert row is not None
    assert row["email"] == "ujuser@test.hu"


def test_db_register_rejects_duplicate_user_or_email(db_connection, clean_tables):
    hashed = bcrypt.hashpw("marletezik".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    cursor = db_connection.cursor()
    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Létező", "User", "anna", "anna@test.hu", hashed))
    db_connection.commit()
    cursor.close()

    controller = AuthController()
    controller.connection = db_connection
    controller.user_model.connection = db_connection

    with patch("app.controllers.auth_controller.messagebox.showinfo"), \
         patch("app.controllers.auth_controller.messagebox.showwarning"), \
         patch("app.controllers.auth_controller.messagebox.showerror"):

        result = controller.register(
            "Teszt",
            "Elek",
            "anna",
            "anna2@test.hu",
            "titok123"
        )

    assert result is False

    cursor = db_connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = %s", ("anna",))
    count = cursor.fetchone()[0]
    cursor.close()

    assert count == 1