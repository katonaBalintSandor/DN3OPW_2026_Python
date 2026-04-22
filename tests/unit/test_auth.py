import bcrypt
from unittest.mock import Mock, patch

from app.controllers.auth_controller import AuthController


def test_authenticate_success():
    fake_user_model = Mock()
    hashed = bcrypt.hashpw("titok123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    fake_user_model.get_user_by_username.return_value = {
        "id": 1,
        "username": "anna",
        "password": hashed
    }

    with patch("app.controllers.auth_controller.UserModel", return_value=fake_user_model), \
         patch("app.controllers.auth_controller.get_connection", return_value=Mock()):

        controller = AuthController()
        result = controller.authenticate("anna", "titok123")

        assert result is not None
        assert result["username"] == "anna"


def test_authenticate_wrong_password_returns_none():
    fake_user_model = Mock()
    hashed = bcrypt.hashpw("titok123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    fake_user_model.get_user_by_username.return_value = {
        "id": 1,
        "username": "anna",
        "password": hashed
    }

    with patch("app.controllers.auth_controller.UserModel", return_value=fake_user_model), \
         patch("app.controllers.auth_controller.get_connection", return_value=Mock()):

        controller = AuthController()
        result = controller.authenticate("anna", "rosszjelszo")

        assert result is None


def test_register_success():
    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = None

    fake_connection = Mock()
    fake_connection.is_connected.return_value = True
    fake_connection.cursor.return_value = fake_cursor

    with patch("app.controllers.auth_controller.UserModel", return_value=Mock()), \
         patch("app.controllers.auth_controller.get_connection", return_value=fake_connection), \
         patch("app.controllers.auth_controller.messagebox.showinfo") as mock_info:

        controller = AuthController()
        result = controller.register(
            "Teszt",
            "Elek",
            "anna",
            "anna@test.hu",
            "titok123"
        )

        assert result is True
        assert fake_cursor.execute.call_count == 2
        fake_connection.commit.assert_called_once()
        mock_info.assert_called_once()


def test_register_duplicate_user_or_email_rejected():
    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = ("already_exists",)

    fake_connection = Mock()
    fake_connection.is_connected.return_value = True
    fake_connection.cursor.return_value = fake_cursor

    with patch("app.controllers.auth_controller.UserModel", return_value=Mock()), \
         patch("app.controllers.auth_controller.get_connection", return_value=fake_connection), \
         patch("app.controllers.auth_controller.messagebox.showwarning") as mock_warning:

        controller = AuthController()
        result = controller.register(
            "Teszt",
            "Elek",
            "anna",
            "anna@test.hu",
            "titok123"
        )

        assert result is False
        mock_warning.assert_called_once()