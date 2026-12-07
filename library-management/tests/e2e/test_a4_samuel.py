import time
from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"

def test_checkout_nonexistent_book(page: Page):
    email = f"e2e_{int(time.time() * 1000)}@gmail.com"   # time makes the email unique every run

    # Creating a member
    page.goto(BASE + "/")
    page.get_by_role("link", name="Manage Members").click()
    page.get_by_label("Name").fill("E2E Tester")
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Member").click()
    expect(page.locator("table")).to_contain_text(email)   # verify that member exists

    # Looking up member ID
    member_id = None
    members = page.request.get(BASE + "/members").json()
    for m in members:
        if m["email"] == email:
            member_id = m["id"]
            break
    assert member_id is not None

    # Attempt to check out with a book that doesn't exist (ID 99999)
    page.get_by_role("link", name="Loans").click()
    page.get_by_label("Book ID").fill("99999")
    page.get_by_label("Member ID").fill(str(member_id))
    page.get_by_role("button", name="Check Out").click()

    # expected outcome is nothing is added to the table
    row = page.locator("table tr", has_text=isbn)
    expect(row).not_to_contain_text("99999")
#    expect(page.locator("table")).not_to_contain_text("99999")

def test_adding_book(page: Page) -> None:
    isbn = f"{int(time.time() * 1000)}"[:13].zfill(13) # 0s are padded until the isbn is 13 digits long
    
    page.goto(BASE + "/")
    page.get_by_role("link", name="Manage Books").click()
    page.get_by_role("textbox", name="Title").click()
    page.get_by_role("textbox", name="Title").fill("E2E Test Book")
    page.get_by_role("textbox", name="Author").click()
    page.get_by_role("textbox", name="Author").fill("Test Author")
    page.get_by_role("textbox", name="ISBN").click()
    page.get_by_role("textbox", name="ISBN").fill(isbn)
    page.get_by_role("button", name="Add Book").click()
    
    # Find the row that contains the isbn created, 
    row = page.locator("table tr", has_text=isbn)
    expect(row).to_have_count(1) # only 1 row with this isbn was added
    expect(row.locator("td")).to_have_text(["E2E Test Book", "Test Author", isbn, "1", "1"]) # validates that book was added correctly
