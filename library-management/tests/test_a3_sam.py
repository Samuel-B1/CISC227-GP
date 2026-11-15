from datetime import date
from unittest.mock import patch

import pytest
from app.models.reservation import Reservation
from app import store

# normal case test the creation of a reservation and the to_dict() function
def test_create_reservation_and_to_dict():
    reservation = Reservation(1, book_id=10, member_id=20)

    # Checking the init funciton of reservation
    assert reservation.id == 1
    assert reservation.book_id == 10
    assert reservation.member_id == 20
    assert reservation.reservation_date == date.today()
    assert reservation.fulfilled is False

    # to_dict returns every field
    assert reservation.to_dict() == {
        "id": 1,
        "book_id": 10,
        "member_id": 20,
        "reservation_date": date.today().isoformat(),
        "fulfilled": False,
    }
    
# test boundary case of listing reservations with none existant
def test_list_reservations_empty(client):
    store.reservations.clear()

    response = client.get("/reservations")

    # expected status code 200 (OK)
    assert response.status_code == 200
    assert response.get_json() == []

# test listing reservations filtered by book and member (normal case)
def test_list_reservations_filters_by_book_and_member(client):
    store.reservations.clear()
    # creating reservations
    store.reservations[1] = Reservation(1, book_id=1, member_id=1)
    store.reservations[2] = Reservation(2, book_id=1, member_id=2)
    store.reservations[3] = Reservation(3, book_id=2, member_id=2)

    # filtering by book and by member
    by_book = client.get("/reservations?book_id=1").get_json()
    by_member = client.get("/reservations?member_id=2").get_json()

    #checking result of filter
    assert sorted(r["id"] for r in by_book) == [1, 2]
    assert sorted(r["id"] for r in by_member) == [2, 3]

# test creating a reservation for a book that does not exist (Error case)
def test_create_reservation_book_not_found(client):
    store.reservations.clear()
    store.books.clear()

    # creating a reservation
    response = client.post("/reservations", json={"book_id": 1, "member_id": 1})

    assert response.status_code == 404
    assert response.get_json() == {"error": "Book not found"}
    assert len(store.reservations) == 0

# testing creating a reservation without existent member (Error case)
def test_create_reservation_member_not_found(client):
    store.reservations.clear()
    store.members.clear()
    
    # creates book
    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2,
    }).get_json()

    # attempts to create reservation for member that doesnt exist
    response = client.post("/reservations", json={"book_id": book["id"], "member_id": 1})

    # verifies error code 404 (not found)
    assert response.status_code == 404
    
    # verifies error response and no reservations are recorded
    assert "error" in response.get_json()
    assert len(store.reservations) == 0

# tests creating a reservation (Normal case)
def test_create_reservation(client):
    store.reservations.clear()
    
    # creating a book
    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2,
    }).get_json()
    
    #creating a member
    member = client.post("/members", json={
        "name": "Test Member",
        "email": "testmember@example.com"
    }).get_json()
    
    # creating a reservation with book and member above
    response = client.post("/reservations", json={"book_id": book['id'], "member_id": member['id']})
    
    # Expected status code 201 (Created)
    assert response.status_code == 201
    data = response.get_json()
    
    # verifies that all data is correctly saved
    assert data["book_id"] == book["id"]
    assert data["member_id"] == member["id"]
    assert data["fulfilled"] is False
    assert len(store.reservations) == 1

# tests adding a book through ui form (Normal case)
def test_view_books_page_post(client):
    store.books.clear()
    
    # creates a book in ui
    response = client.post("/ui/books", data= {
            "title": "Python Basics",
            "author": "John Doe",
            "isbn": "123456789",
            "total_copies": 2,})
    
    # status code 302 (Found) expected
    assert response.status_code == 302
    assert response.headers["Location"] == "/ui/books"

    # verifies that exactly one book saved, with the form values
    assert len(store.books) == 1
    book = list(store.books.values())[0]
    assert book.title == "Python Basics"
    assert book.author == "John Doe"
    assert book.isbn == "123456789"
    assert book.total_copies == 2      
    assert book.available_copies == 2 
    
# tests case of a book with 0 copies (Boundary case)
def test_view_books_page_no_copies_post(client):
    store.books.clear()
    
    # creates book in ui
    response = client.post("/ui/books", data= {
            "title": "Python Basics",
            "author": "John Doe",
            "isbn": "123456789",
            "total_copies": 0,})
    
    # exected status code 302 (Found)
    assert response.status_code == 302
    assert response.headers["Location"] == "/ui/books"

    # verifies exactly one book saved, with the form values 0 copies remains 0
    assert len(store.books) == 1
    book = list(store.books.values())[0]
    assert book.title == "Python Basics"
    assert book.author == "John Doe"
    assert book.isbn == "123456789"
    assert book.total_copies == 0          
    assert book.available_copies == 0     
    
# tests viewing books page (normal case)
def test_view_books_page_get(client):
    store.books.clear()
    
    # creates book
    client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2,
    })

    # loads books page
    response = client.get("/ui/books")

    # expected status code 200 (OK)
    assert response.status_code == 200
    assert b"Python Basics" in response.data
    
# tests book deletion (Normal case)
def test_book_delete_page(client):
    store.books.clear()
    
    #creates book
    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2,
    }).get_json()
    
    # delete book through UI
    response = client.post(f"/ui/books/{book['id']}/delete")
    
    # expected status code 302 (found)
    assert response.status_code == 302
    assert len(store.books) == 0

# tests book deletion of a nonexistent book (Error case)
def test_book_delete_page_nonexistent_book(client):
    store.books.clear()
    
    # creates a book
    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2,
    }).get_json()

    # attempts to delete non-existent book 'id' = 999
    response = client.post("/ui/books/999/delete")

    # Error case: deleting a missing book still redirects without crashing status code 302 (redirect)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/ui/books")

    # State: the existing book was not touched
    assert len(store.books) == 1
    assert book["id"] in store.books
    
# members page test (Normal case)
def test_members_page(client):
    store.members.clear()
    
    # creating a member in ui
    response = client.post("/ui/members", data= {
        "name": "Test Member",
        "email": "testmember@example.com"
    })
    
    # status 302 found expected
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/ui/members")

    # verifying 1 member in store with expected form values
    assert len(store.members) == 1
    member = list(store.members.values())[0]
    assert member.name == "Test Member"
    assert member.email == "testmember@example.com"
  
# missing field error case test  
def test_members_missing_field_page(client):
    store.members.clear()
    
    # creating a member with only name
    response = client.post("/ui/members", data= {
        "name": "Test Member",
    })
    
    # Error: missing required field means member is rejected error code 400 (Bad Request)
    assert response.status_code == 400

    # member should not be saved
    assert len(store.members) == 0
    
    
# tests for checkout still succeeds with notification failure (Error case)  
def test_checkout_succeeds_notification_fails_stub(client, monkeypatch):
    # Stub: the notification service always fails
    monkeypatch.setattr(
        "app.routes.loans.notification_service.send_notification",
        lambda recipient, subject, message: False,
    )

    # creating a book
    book = client.post("/books", json={
        "title": "Learning Python",
        "author": "Test Author",
        "isbn": "9781234567891",
        "total_copies": 2,
    }).get_json()

    # creating a member
    member = client.post("/members", json={
        "name": "Test Member",
        "email": "testmember@example.com",
    }).get_json()

    # creating a loan
    response = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": member["id"],
    })

    # checkout succeeded despite the failed notification status 201 (created)
    assert response.status_code == 201
    
    # checks that the correct member and book are recorded for the loan
    loan = response.get_json()
    assert loan["book_id"] == book["id"]
    assert loan["member_id"] == member["id"]

    # check book state and loan state in store
    assert loan["id"] in store.loans
    book_response = client.get(f"/books/{book['id']}").get_json()
    assert book_response["available_copies"] == 1
   
# tests failed checkout sends no notification (Error case) 
def test_checkout_notification_fail_mock(client):

    with patch(
        "app.routes.loans.notification_service.send_notification"
    ) as mock_send:

        # creating book
        book = client.post("/books", json={
            "title": "Learning Python",
            "author": "Test Author",
            "isbn": "9781234567891",
            "total_copies": 2,
        }).get_json()

        loans_before = len(store.loans)

        # Member 999 does not exist, so checkout must be rejected
        response = client.post("/loans", json={
            "book_id": book["id"],
            "member_id": 999,
        })

        # verifying checkout rejected and nothing changed, expected 404 (not found)
        assert response.status_code == 404
        assert "error" in response.get_json()
        assert len(store.loans) == loans_before
        book_after = client.get(f"/books/{book['id']}").get_json()
        assert book_after["available_copies"] == 2

        # verifies the notification was never sent
        mock_send.assert_not_called()