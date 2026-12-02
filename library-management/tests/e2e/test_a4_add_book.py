import time
from playwright.sync_api import Page, Playwright, expect, sync_playwright

BASE = "http://127.0.0.1:5000"

def test_add_member(page: Page):
    email = f"e2e_{int(time.time()*1000)}@gmail.com"   # time makes the email unique on every run

    # Creating a member
    page.goto(BASE + "/")
    page.get_by_role("link", name="Manage Members").click()
    page.get_by_label("Name").fill("E2E Tester")
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Member").click()
    
    expect(page.locator("table")).to_contain_text(email) #verify that the member exists
        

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
    expect(page.locator("table")).not_to_contain_text("99999")

