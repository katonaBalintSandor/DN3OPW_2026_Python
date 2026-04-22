from unittest.mock import Mock, patch
from app.model.book_model import BookModel


def test_lease_book_success_when_stock_available():
    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = {"quantity": 3}
    fake_cursor.rowcount = 1

    fake_connection = Mock()
    fake_connection.is_connected.return_value = True
    fake_connection.cursor.return_value = fake_cursor

    with patch("app.model.book_model.get_connection", return_value=fake_connection):
        model = BookModel()
        result = model.lease_book(user_id=1, library_id=1, book_id=1)

        assert result is True
        assert fake_cursor.execute.call_count == 3
        fake_connection.start_transaction.assert_called_once()
        fake_connection.commit.assert_called_once()


def test_lease_book_fails_when_no_stock():
    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = {"quantity": 0}

    fake_connection = Mock()
    fake_connection.is_connected.return_value = True
    fake_connection.cursor.return_value = fake_cursor

    with patch("app.model.book_model.get_connection", return_value=fake_connection):
        model = BookModel()
        result = model.lease_book(user_id=1, library_id=1, book_id=1)

        assert result is False