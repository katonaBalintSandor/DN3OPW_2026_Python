from unittest.mock import Mock, patch

from app.model.book_model import BookModel


def make_book(book_id, quantity=2, popularity=0):
    return {
        "id": book_id,
        "title": f"Book {book_id}",
        "author": f"Author {book_id}",
        "picture": f"book_{book_id}.png",
        "category": "regeny",
        "description": f"Description {book_id}",
        "release_date": None,
        "library_id": 1,
        "quantity": quantity,
        "popularity": popularity,
    }


def test_seen_books_not_returned():
    candidates = [
        make_book(1),
        make_book(2),
        make_book(3),
    ]

    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=True), \
         patch.object(BookModel, "_get_candidate_books", return_value=candidates), \
         patch.object(BookModel, "_build_content_dataframe", return_value=Mock()), \
         patch.object(BookModel, "_get_user_history", return_value={
             "leased_book_ids": {1},
             "rated_book_ids": set(),
             "interacted_book_ids": {1}
         }), \
         patch.object(BookModel, "_get_collaborative_scores", return_value={2: 0.8, 3: 0.7}), \
         patch.object(BookModel, "_get_content_scores", return_value={2: 0.6, 3: 0.5}), \
         patch.object(BookModel, "_normalize_scores", side_effect=lambda x: x):

        result = model.get_recommendations_for_user(user_id=1)

        ids = [book["id"] for book in result]

        assert 1 not in ids
        assert 2 in ids
        assert 3 in ids


def test_new_user_gets_fallback_when_no_candidates():
    fallback_books = [
        make_book(11),
        make_book(12),
    ]

    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=True), \
         patch.object(BookModel, "_get_candidate_books", return_value=[]), \
         patch.object(BookModel, "_get_fallback_books", return_value=fallback_books):

        result = model.get_recommendations_for_user(user_id=99)

        assert len(result) == 2
        assert result[0]["id"] == 11
        assert result[1]["id"] == 12


def test_recommendations_return_max_6():
    candidates = [make_book(i) for i in range(1, 10)]

    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=True), \
         patch.object(BookModel, "_get_candidate_books", return_value=candidates), \
         patch.object(BookModel, "_build_content_dataframe", return_value=Mock()), \
         patch.object(BookModel, "_get_user_history", return_value={
             "leased_book_ids": set(),
             "rated_book_ids": set(),
             "interacted_book_ids": set()
         }), \
         patch.object(BookModel, "_get_collaborative_scores", return_value={}), \
         patch.object(BookModel, "_get_content_scores", return_value={}), \
         patch.object(BookModel, "_normalize_scores", side_effect=lambda x: x):

        result = model.get_recommendations_for_user(user_id=1, limit=10)

        assert len(result) == 6


def test_nonexistent_user_returns_empty_list():
    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=False):
        result = model.get_recommendations_for_user(user_id=999)

        assert result == []


def test_fallback_does_not_duplicate_existing_recommendations():
    candidates = [make_book(1), make_book(2)]

    fallback_books = [
        make_book(2),   # duplikált
        make_book(3),
        make_book(4),
    ]

    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=True), \
         patch.object(BookModel, "_get_candidate_books", return_value=candidates), \
         patch.object(BookModel, "_build_content_dataframe", return_value=Mock()), \
         patch.object(BookModel, "_get_user_history", return_value={
             "leased_book_ids": set(),
             "rated_book_ids": set(),
             "interacted_book_ids": set()
         }), \
         patch.object(BookModel, "_get_collaborative_scores", return_value={1: 0.9, 2: 0.8}), \
         patch.object(BookModel, "_get_content_scores", return_value={1: 0.9, 2: 0.8}), \
         patch.object(BookModel, "_normalize_scores", side_effect=lambda x: x), \
         patch.object(BookModel, "_get_fallback_books", return_value=fallback_books):

        result = model.get_recommendations_for_user(user_id=1, limit=4)

        ids = [book["id"] for book in result]

        assert ids.count(2) == 1
        assert len(ids) == len(set(ids))


def test_interacted_books_are_filtered_out_before_scoring():
    candidates = [make_book(1), make_book(2), make_book(3)]

    model = BookModel()
    model.connection = Mock()

    with patch.object(BookModel, "_user_exists", return_value=True), \
         patch.object(BookModel, "_get_candidate_books", return_value=candidates), \
         patch.object(BookModel, "_build_content_dataframe", return_value=Mock()), \
         patch.object(BookModel, "_get_user_history", return_value={
             "leased_book_ids": {1},
             "rated_book_ids": {2},
             "interacted_book_ids": {1, 2}
         }), \
         patch.object(BookModel, "_get_collaborative_scores", return_value={3: 0.9}), \
         patch.object(BookModel, "_get_content_scores", return_value={3: 0.7}), \
         patch.object(BookModel, "_normalize_scores", side_effect=lambda x: x):

        result = model.get_recommendations_for_user(user_id=1)

        ids = [book["id"] for book in result]

        assert 1 not in ids
        assert 2 not in ids
        assert 3 in ids