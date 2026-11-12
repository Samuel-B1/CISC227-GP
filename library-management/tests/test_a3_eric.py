from unittest.mock import patch

def test_checkout_notification_success_stub(client, monkeypatch):
    """Test successful checkout when notification service returns True."""

    # Replace the notification function with a stub that always succeeds.
    monkeypatch.setattr(
        "app.routes.loans.notification_service.send_notification",
        lambda recipient, subject, message: True
    )

    # Create a book.
    book = client.post("/books", json={
        "title": "Learning Python",
        "author": "Test Author",
        "isbn": "9781234567891",
        "total_copies": 2
    }).get_json()

    # Create a member.
    member = client.post("/members", json={
        "name": "Test Member",
        "email": "testmember@example.com"
    }).get_json()

    # Check out the book.
    response = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": member["id"]
    })

    # Verify the checkout succeeded.
    assert response.status_code == 201

    loan = response.get_json()
    assert loan["book_id"] == book["id"]
    assert loan["member_id"] == member["id"]

    # Verify the book's available copies decreased.
    book_response = client.get(f"/books/{book['id']}")
    assert book_response.get_json()["available_copies"] == 1


def test_checkout_notification_success_mock(client):
    """Verify checkout sends the correct notification details."""

    # Replace the notification function with a mock.
    with patch(
        "app.routes.loans.notification_service.send_notification",
        return_value=True
    ) as mock_send:

        # Create a book.
        book = client.post("/books", json={
            "title": "Learning Python",
            "author": "Test Author",
            "isbn": "9781234567891",
            "total_copies": 2
        }).get_json()

        # Create a member.
        member = client.post("/members", json={
            "name": "Test Member",
            "email": "testmember@example.com"
        }).get_json()

        # Check out the book.
        response = client.post("/loans", json={
            "book_id": book["id"],
            "member_id": member["id"]
        })

        # Verify the checkout succeeded and created the correct loan.
        assert response.status_code == 201

        loan = response.get_json()
        assert loan["book_id"] == book["id"]
        assert loan["member_id"] == member["id"]

        # Verify the notification was sent exactly once.
        mock_send.assert_called_once_with(
            "testmember@example.com",
            "Book Checkout Confirmation",
            f"Your checkout of book {book['id']} was successful."
        )