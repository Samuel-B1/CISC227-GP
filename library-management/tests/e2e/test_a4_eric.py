import time
from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"


def test_add_member_success(page: Page):
    name = "E2E Test Member"
    email = f"e2e_eric_{int(time.time() * 1000)}@gmail.com"

    #members page
    page.goto(BASE + "/")
    page.get_by_role("link", name="Manage Members").click()

    #member information
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)

    #submit the form
    page.get_by_role("button", name="Add Member").click()

    #verify the member was successfully added
    row = page.locator("table tr").filter(has_text=email)
    expect(row).to_have_count(1)
    expect(row).to_contain_text(name)
    expect(row).to_contain_text(email)
    

def test_checkout_unavailable_book(page: Page):
    unique_id = str(int(time.time() * 1000))
    isbn = unique_id[:13].zfill(13)
    email1 = f"eric_first_{unique_id}@gmail.com"
    email2 = f"eric_second_{unique_id}@gmail.com"

    page.goto(BASE + "/")
    page.get_by_role("link", name="Manage Books").click()
    page.get_by_label("Title").fill("E2E Boundary Book")
    page.get_by_label("Author").fill("Test Author")
    page.get_by_label("ISBN").fill(isbn)
    page.locator('input[name="total_copies"]').fill("1")
    page.get_by_role("button", name="Add Book").click()

    book_row = page.locator("table tr").filter(has_text=isbn)
    expect(book_row).to_have_count(1)

    books = page.request.get(BASE + "/books").json()
    book_id = next(b["id"] for b in books if b["isbn"] == isbn)

    page.get_by_role("link", name="Members", exact=True).click()

    page.get_by_label("Name").fill("First Member")
    page.get_by_label("Email").fill(email1)
    page.get_by_role("button", name="Add Member").click()

    page.get_by_label("Name").fill("Second Member")
    page.get_by_label("Email").fill(email2)
    page.get_by_role("button", name="Add Member").click()

    members = page.request.get(BASE + "/members").json()
    member1_id = next(m["id"] for m in members if m["email"] == email1)
    member2_id = next(m["id"] for m in members if m["email"] == email2)

    page.get_by_role("link", name="Loans", exact=True).click()
    page.get_by_label("Book ID").fill(str(book_id))
    page.get_by_label("Member ID").fill(str(member1_id))
    page.get_by_role("button", name="Check Out").click()

    rows = page.locator("table tbody tr")
    loan_count = rows.count()

    loans = page.request.get(BASE + "/loans").json()
    assert any
    (
        loan["book_id"] == book_id
        and loan["member_id"] == member1_id
        for loan in loans
    )

    page.get_by_label("Book ID").fill(str(book_id))
    page.get_by_label("Member ID").fill(str(member2_id))
    page.get_by_role("button", name="Check Out").click()

    expect(rows).to_have_count(loan_count)

    page.get_by_role("link", name="Books", exact=True).click()
    book_row = page.locator("table tr").filter(has_text=isbn)
    expect(book_row.locator("td").nth(5)).to_have_text("0")