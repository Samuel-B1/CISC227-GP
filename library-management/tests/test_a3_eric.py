from unittest.mock import patch

from datetime import date, timedelta
from app.models.loan import LOAN_PERIOD_DAYS

from app import store
from app.models.loan import Loan

#test successful checkout when notification service returns True.
def test_checkout_notification_success_stub(client, monkeypatch):

    #replace the notification function with a stub that always succeeds.
    monkeypatch.setattr(
        "app.routes.loans.notification_service.send_notification",
        lambda recipient, subject, message: True
    )

    #create a book.
    book = client.post("/books", json={
        "title": "Learning Python",
        "author": "Test Author",
        "isbn": "9781234567891",
        "total_copies": 2
    }).get_json()

    #create a member.
    member = client.post("/members", json={
        "name": "Test Member",
        "email": "testmember@example.com"
    }).get_json()

    #check out the book.
    response = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": member["id"]
    })

    #verify the checkout succeeded.
    assert response.status_code == 201

    loan = response.get_json()
    assert loan["book_id"] == book["id"]
    assert loan["member_id"] == member["id"]

    #verify the book's available copies decreased.
    book_response = client.get(f"/books/{book['id']}")
    assert book_response.get_json()["available_copies"] == 1

#verify checkout sends the correct notification details.
def test_checkout_notification_success_mock(client):

    #replace the notification function with a mock.
    with patch(
        "app.routes.loans.notification_service.send_notification",
        return_value=True
    ) as mock_send:

        book = client.post("/books", json={
            "title": "Learning Python",
            "author": "Test Author",
            "isbn": "9781234567891",
            "total_copies": 2
        }).get_json()

        member = client.post("/members", json={
            "name": "Test Member",
            "email": "testmember@example.com"
        }).get_json()

        response = client.post("/loans", json={
            "book_id": book["id"],
            "member_id": member["id"]
        })

        #verify the checkout succeeded and created the correct loan.
        assert response.status_code == 201

        loan = response.get_json()
        assert loan["book_id"] == book["id"]
        assert loan["member_id"] == member["id"]

        #verify the notification was sent exactly once.
        mock_send.assert_called_once_with(
            "testmember@example.com",
            "Book Checkout Confirmation",
            f"Your checkout of book {book['id']} was successful."
        )
        
        #confirm checkout updated the book's available copies.
        book_response = client.get(f"/books/{book['id']}")
        assert book_response.get_json()["available_copies"] == 1

#test updating an existing book.   
def test_update_book_success(client):

    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2
    }).get_json()

    response = client.put(f"/books/{book['id']}", json={
        "title": "Advanced Python",
        "author": "Jane Smith",
        "isbn": "987654321",
        "total_copies": 3,
        "available_copies": 3
    })

    assert response.status_code == 200

    updated_book = response.get_json()
    assert updated_book["title"] == "Advanced Python"
    assert updated_book["author"] == "Jane Smith"
    assert updated_book["isbn"] == "987654321"
    assert updated_book["total_copies"] == 3
    assert updated_book["available_copies"] == 3

#test updating a book that does not exist.
def test_update_book_not_found(client):

    response = client.put("/books/9999", json={
        "title": "Unknown Book"
    })

    assert response.status_code == 404
    assert response.get_json()["error"] == "Book not found"

#test that updating one field preserves the other fields
def test_update_book_partial(client):

    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2
    }).get_json()

    response = client.put(f"/books/{book['id']}", json={
        "title": "Advanced Python"
    })

    assert response.status_code == 200

    updated_book = response.get_json()
    assert updated_book["title"] == "Advanced Python"
    assert updated_book["author"] == "John Doe"
    assert updated_book["isbn"] == "123456789"
    assert updated_book["total_copies"] == 2
    assert updated_book["available_copies"] == 2

#test that renewing an active loan extends its due date
def test_renew_loan_success(client):

    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2
    }).get_json()

    member = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    }).get_json()

    checkout = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": member["id"]
    })

    assert checkout.status_code == 201
    loan = checkout.get_json()
    original_due_date = date.fromisoformat(loan["due_date"])

    response = client.put(f"/loans/{loan['id']}/renew")

    assert response.status_code == 200

    renewed_loan = response.get_json()
    new_due_date = date.fromisoformat(renewed_loan["due_date"])

    assert new_due_date == original_due_date + timedelta(days=LOAN_PERIOD_DAYS)
    assert renewed_loan["return_date"] is None

#test renewing a loan that does not exist.
def test_renew_loan_not_found(client):

    response = client.put("/loans/9999/renew")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Loan not found"

#test that a returned loan cannot be renewed.
def test_renew_loan_already_returned(client):

    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2
    }).get_json()

    member = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    }).get_json()

    checkout = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": member["id"]
    })

    assert checkout.status_code == 201
    loan = checkout.get_json()
    original_due_date = loan["due_date"]

    #return the book before trying to renew it.
    returned = client.put(f"/loans/{loan['id']}/return")
    assert returned.status_code == 200

    response = client.put(f"/loans/{loan['id']}/renew")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Loan already returned"

    #confirm that the failed renewal did not change the due date.
    assert store.loans[loan["id"]].due_date.isoformat() == original_due_date

#test updating an existing member.
def test_update_member_success(client):

    member = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    }).get_json()

    response = client.put(f"/members/{member['id']}", json={
        "name": "John Doe",
        "email": "john.doe@example.com"
    })

    assert response.status_code == 200

    updated_member = response.get_json()
    assert updated_member["id"] == member["id"]
    assert updated_member["name"] == "John Doe"
    assert updated_member["email"] == "john.doe@example.com"

#test updating a member that does not exist.
def test_update_member_not_found(client):

    response = client.put("/members/9999", json={
        "name": "Unknown Member"
    })

    assert response.status_code == 404
    assert response.get_json()["error"] == "Member not found"

#test that updating only the name preserves the email.
def test_update_member_partial(client):

    member = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    }).get_json()

    response = client.put(f"/members/{member['id']}", json={
        "name": "John Doe"
    })

    assert response.status_code == 200

    updated_member = response.get_json()
    assert updated_member["name"] == "John Doe"
    assert updated_member["email"] == "john@example.com"


#test requesting a fine for a nonexistent loan.
def test_get_fine_not_found(client):

    response = client.get("/loans/9999/fine")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Loan not found"

#test that a loan with a future due date has no fine.
def test_get_fine_not_overdue(client):

    loan = Loan(
        id=100,
        book_id=1,
        member_id=1,
        due_date=date.today() + timedelta(days=5)
    )
    store.loans[100] = loan

    response = client.get("/loans/100/fine")

    assert response.status_code == 200
    assert response.get_json()["loan_id"] == 100
    assert response.get_json()["fine_amount"] == 0.0

#test the fine for a book overdue by four days.
def test_get_fine_overdue(client):

    loan = Loan(
        id=101,
        book_id=1,
        member_id=1,
        due_date=date.today() - timedelta(days=4)
    )
    store.loans[101] = loan

    response = client.get("/loans/101/fine")

    assert response.status_code == 200
    assert response.get_json()["loan_id"] == 101
    assert response.get_json()["fine_amount"] == 1.0

#test that a returned loan's fine stops on its return date.
def test_get_fine_returned_loan(client):

    loan = Loan(
        id=102,
        book_id=1,
        member_id=1,
        due_date=date.today() - timedelta(days=10)
    )

    loan.return_date = date.today() - timedelta(days=7)
    store.loans[102] = loan

    response = client.get("/loans/102/fine")

    assert response.status_code == 200
    assert response.get_json()["fine_amount"] == 0.75