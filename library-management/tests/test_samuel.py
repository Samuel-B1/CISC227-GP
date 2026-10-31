# Search books by ID test ----------------------------------------------
def test_get_book_by_id(client):
    ##Test retrieving a book by its ID.
    payload = {
            "title": "test book",
            "author": "cool author",
            "isbn": "9929394092309850",
            "total_copies": 2,
        }
    book = client.post("/books", json=payload).get_json()

    response = client.get(f"/books/{book['id']}")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == book["id"]
    assert data["title"] == payload["title"]
    assert data["author"] == payload["author"]
    assert data["isbn"] == payload["isbn"]
    assert data["available_copies"] == payload["total_copies"]

# Search books by title test ----------------------------------------------
def test_get_book_by_title(client):
    client.post("/books", json={"title": "test book", "author": "cool author",
                                "isbn": "1", "total_copies": 1})
    client.post("/books", json={"title": "other book", "author": "someone else",
                                "isbn": "2", "total_copies": 1})

    response = client.get("/books?search=test book")
    assert response.status_code == 200
    results = response.get_json()
    assert len(results) == 1
    assert results[0]["title"] == "test book"
    
# Search books by author test
def test_get_book_by_author(client):
    client.post("/books", json={"title": "test book", "author": "cool author",
                                "isbn": "1", "total_copies": 1})
    client.post("/books", json={"title": "other book", "author": "someone else",
                                "isbn": "2", "total_copies": 1})

    response = client.get("/books?search=COOL AUTHOR")
    assert response.status_code == 200
    results = response.get_json()
    assert len(results) == 1
    assert results[0]["author"] == "cool author"

#delete book test
def test_delete_book(client):
    payload = {
            "title": "test book",
            "author": "cool author",
            "isbn": "9929394092309850",
            "total_copies": 2,
        }
    response = client.post("/books", json=payload)
    
    assert response.status_code == 201
    data = response.get_json()
    assert data["id"] == 1
    
    delete_response = client.delete(f"/books/{data['id']}")
    assert delete_response.status_code == 204
    
    get_response = client.get(f"/books/{data['id']}")
    assert get_response.status_code == 404

#loan multiple copies test
def test_loan_multiple_copies(client):
    ##Checking out a book with no copies left is rejected, and availability never goes below zero.
    payload = {
            "title": "test book",
            "author": "cool author",
            "isbn": "9929394092309850",
            "total_copies": 1,
        }
    book = client.post("/books", json=payload).get_json()

    member1 = client.post("/members", json={"name": "Member One", "email": "member1@example.com"}).get_json()
    member2 = client.post("/members", json={"name": "Member Two", "email": "member2@example.com"}).get_json()

    first = client.post("/loans", json={"book_id": book["id"], "member_id": member1["id"]})
    assert first.status_code == 201
    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 0

    second = client.post("/loans", json={"book_id": book["id"], "member_id": member2["id"]})
    assert second.status_code >= 400

    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 0

    loans = client.get("/loans").get_json()
    assert len(loans) == 1
    assert loans[0]["member_id"] == member1["id"]
    
# checkout limit matches number of copies test
def test_checkout_limit_matches_total_copies(client):
    book = client.post("/books", json={"title": "test book", "author": "cool author",
                                       "isbn": "1", "total_copies": 3}).get_json()
    members = [client.post("/members", json={"name": f"Member {i}",
                                             "email": f"member{i}@example.com"}).get_json()
               for i in range(4)]

    for m in members[:3]:
        response = client.post("/loans", json={"book_id": book["id"], "member_id": m["id"]})
        assert response.status_code == 201

    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 0

    fourth = client.post("/loans", json={"book_id": book["id"], "member_id": members[3]["id"]})
    assert fourth.status_code == 409
    assert fourth.get_json()["error"] == "No copies available"
    assert len(client.get("/loans").get_json()) == 3
    
# checkout with no copies in stock test
def test_checkout_book_with_zero_copies_rejected(client):
    book = client.post("/books", json={"title": "test book", "author": "cool author",
                                       "isbn": "1", "total_copies": 0}).get_json()
    member = client.post("/members", json={"name": "Member One",
                                            "email": "member1@example.com"}).get_json()

    assert book["available_copies"] == 0

    response = client.post("/loans", json={"book_id": book["id"], "member_id": member["id"]})
    assert response.status_code == 409
    assert response.get_json()["error"] == "No copies available"

    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 0
    assert client.get("/loans").get_json() == []

# return a book test
def test_return_book(client):
    # Create a book and a member
    book_payload = {
        "title": "Test Book",
        "author": "Test Author",
        "isbn": "1234567890",
        "total_copies": 1
    }
    book = client.post("/books", json=book_payload).get_json()

    member_payload = {
        "name": "Test Member",
        "email": "testmember@example.com"
    }
    member = client.post("/members", json=member_payload).get_json()

    loan_response = client.post("/loans", json={"book_id": book["id"],
                                                "member_id": member["id"]})
    assert loan_response.status_code == 201
    loan = loan_response.get_json()

    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 0

    return_response = client.put(f"/loans/{loan['id']}/return")
    assert return_response.status_code == 200

    assert client.get(f"/books/{book['id']}").get_json()["available_copies"] == 1

    loans = client.get("/loans").get_json()
    returned = next(l for l in loans if l["id"] == loan["id"])
    assert returned["return_date"] is not None

#list all loans test
def test_list_all_loans(client):
    book = client.post("/books", json={"title": "Test Book", "author": "Test Author",
                                       "isbn": "1234567890", "total_copies": 1}).get_json()
    member = client.post("/members", json={"name": "Test Member",
                                           "email": "testmember@example.com"}).get_json()
    client.post("/loans", json={"book_id": book["id"], "member_id": member["id"]})

    response = client.get("/loans")
    assert response.status_code == 200
    loans = response.get_json()
    assert len(loans) == 1
    assert loans[0]["book_id"] == book["id"]
    assert loans[0]["member_id"] == member["id"]
    assert loans[0]["loan_date"] is not None
    assert loans[0]["due_date"] is not None
    assert loans[0]["return_date"] is None