from unittest.mock import Mock, patch

from app.model.topic_model import TopicModel


def test_only_owner_can_delete_topic():
    check_cursor = Mock()
    check_cursor.fetchone.return_value = {"user_id": 10}

    fake_connection = Mock()
    fake_connection.cursor.return_value = check_cursor

    with patch("app.model.topic_model.get_connection", return_value=fake_connection):
        model = TopicModel()

        result = model.delete_topic_if_owner(topic_id=1, user_id=20)

        assert result is False
        fake_connection.commit.assert_not_called()


def test_owner_can_delete_topic():
    check_cursor = Mock()
    check_cursor.fetchone.return_value = {"user_id": 10}

    delete_cursor = Mock()
    delete_cursor.rowcount = 1

    fake_connection = Mock()
    fake_connection.cursor.side_effect = [check_cursor, delete_cursor]

    with patch("app.model.topic_model.get_connection", return_value=fake_connection):
        model = TopicModel()

        result = model.delete_topic_if_owner(topic_id=1, user_id=10)

        assert result is True
        assert delete_cursor.execute.call_count == 2
        fake_connection.commit.assert_called_once()