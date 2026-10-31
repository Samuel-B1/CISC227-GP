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
