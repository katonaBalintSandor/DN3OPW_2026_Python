from unittest.mock import Mock, patch

from app.model.topic_model import TopicModel


def test_only_owner_can_delete_topic():
    first_cursor = Mock()
    first_cursor.fetchone.return_value = {"user_id": 10}

    fake_connection = Mock()
    fake_connection.cursor.return_value = first_cursor

    with patch("app.model.topic_model.get_connection", return_value=fake_connection):
        model = TopicModel()

        result = model.delete_topic_if_owner(1, 20)

        assert result is False


def test_owner_can_delete_topic():
    first_cursor = Mock()
    first_cursor.fetchone.return_value = {"user_id": 10}

    second_cursor = Mock()
    second_cursor.rowcount = 1

    fake_connection = Mock()
    fake_connection.cursor.side_effect = [first_cursor, second_cursor]

    with patch("app.model.topic_model.get_connection", return_value=fake_connection):
        model = TopicModel()

        result = model.delete_topic_if_owner(1, 10)

        assert result is True
        fake_connection.commit.assert_called_once()