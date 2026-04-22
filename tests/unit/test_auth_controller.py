import bcrypt
from unittest.mock import Mock, patch

from app.controllers.auth_controller import AuthController


def test_authenticate_success():
    fake_user_model = Mock()

    hashed = bcrypt.hashpw("titok123".encode(), bcrypt.gensalt()).decode()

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