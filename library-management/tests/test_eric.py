
def test_add_member(client):
    """Test that a member can be added and retrieved."""

    payload = {
        "name": "John Smith",
        "email": "john@example.com"
    }

    response = client.post("/members", json=payload)

    assert response.status_code == 201

    data = response.get_json()

    assert data["name"] == "John Smith"
    assert data["email"] == "john@example.com"
    assert data["id"] == 1

    response = client.get("/members")

    assert response.status_code == 200

    members = response.get_json()

    assert len(members) == 1
    assert members[0]["name"] == "John Smith"


def test_list_members(client):
    """Test that all added members appear in the member list."""

    client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    })

    client.post("/members", json={
        "name": "John Conner",
        "email": "John@example.com"
    })

    response = client.get("/members")

    assert response.status_code == 200

    members = response.get_json()

    assert len(members) == 2
    assert members[0]["name"] == "John Smith"
    assert members[1]["name"] == "John Conner"


def test_view_member(client):
    """Test that a member can be retrieved by ID."""

    response = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    })

    member_id = response.get_json()["id"]

    response = client.get(f"/members/{member_id}")

    assert response.status_code == 200

    data = response.get_json()

    assert data["id"] == member_id
    assert data["name"] == "John Smith"
    assert data["email"] == "john@example.com"

    response = client.get("/members/999")

    assert response.status_code == 404


def test_delete_member(client):
    """Test that a member can be deleted."""

    response = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    })

    member_id = response.get_json()["id"]

    response = client.delete(f"/members/{member_id}")

    assert response.status_code == 204

    response = client.get(f"/members/{member_id}")

    assert response.status_code == 404

    response = client.get("/members")

    assert response.get_json() == []


def test_checkout_book(client):
    """Test that checking out a book creates a loan and reduces availability."""

    response = client.post("/books", json={
        "title": "Python Basics",
        "author": "John Doe",
        "isbn": "123456789",
        "total_copies": 2
    })

    book_id = response.get_json()["id"]

    response = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    })

    member_id = response.get_json()["id"]

    response = client.post("/loans", json={
        "book_id": book_id,
        "member_id": member_id
    })

    assert response.status_code == 201

    loan = response.get_json()

    assert loan["book_id"] == book_id
    assert loan["member_id"] == member_id
    assert loan["return_date"] is None

    response = client.get(f"/books/{book_id}")

    book = response.get_json()

    assert book["available_copies"] == 1

def test_checkout_nonexistent_book(client):
    """Test that checking out a nonexistent book returns 404."""

    response = client.post("/members", json={
        "name": "John Smith",
        "email": "john@example.com"
    })

    member_id = response.get_json()["id"]

    response = client.post("/loans", json={
        "book_id": 999,
        "member_id": member_id
    })

    assert response.status_code == 404

    data = response.get_json()
    assert data["error"] == "Book not found"

def test_checkout_nonexistent_member(client):
    #create a valid book
    book = client.post("/books", json={
        "title": "Python Basics",
        "author": "Test Author",
        "isbn": "9781234567890",
        "total_copies": 2
    }).get_json()

    response = client.post("/loans", json={
        "book_id": book["id"],
        "member_id": 999
    })

    assert response.status_code == 404
    assert response.get_json()["error"] == "Member not found"

    book_response = client.get(f"/books/{book['id']}")
    assert book_response.get_json()["available_copies"] == 2
    
def test_checkout_valid_member_after_validation(client):
    #create a book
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

    assert response.status_code == 201
    assert response.get_json()["member_id"] == member["id"]
    assert response.get_json()["book_id"] == book["id"]

    book_response = client.get(f"/books/{book['id']}")
    assert book_response.get_json()["available_copies"] == 1