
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
