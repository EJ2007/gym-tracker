"""Run with the local demo API on 8000 and the production dashboard on 3036."""

import os

from playwright.sync_api import Page, expect, sync_playwright


SITE = "http://127.0.0.1:3036"
PLANS = SITE + "/api/plans"


def check_width(page: Page):
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def check_builder(page: Page):
    page.goto(SITE + "/routines")
    expect(page.get_by_role("article")).to_have_count(1)
    before = page.request.get(PLANS).json()
    assert [plan["name"] for plan in before] == ["Push Day"]
    page.get_by_role("link", name="New routine").press("Enter")
    expect(page).to_have_url(SITE + "/routines/new")
    expect(page.get_by_role("link", name="Routines", exact=True)).to_have_attribute("aria-current", "page")
    name = page.get_by_label("Routine name")
    name.fill("   ")
    page.get_by_label("Exercise 1", exact=True).fill("Row")
    add = page.get_by_role("button", name="Add exercise")
    add.click()
    page.get_by_label("Exercise 2", exact=True).fill("Remove me")
    add.click()
    page.get_by_label("Exercise 3", exact=True).fill("Cable curl")
    page.get_by_label("Sets").last.fill("2")
    page.get_by_label("Reps").last.fill("8")
    page.get_by_label("kg").last.fill("12.5")
    page.get_by_role("button", name="Remove exercise 2").click()
    check_width(page)

    save = page.get_by_role("button", name="Save routine")
    alert = page.get_by_role("form").get_by_role("alert")
    save.click()
    expect(alert).to_contain_text("routine name")
    assert page.request.get(PLANS).json() == before
    name.fill("Pull Day")

    # Keep the draft through a failed submission, then save it through the real API.
    page.route(PLANS, lambda route: route.fulfill(status=503), times=1)
    save.click()
    expect(alert).to_contain_text("entries")
    expect(name).to_have_value("Pull Day")
    with page.expect_response(lambda response: response.request.method == "POST") as result:
        save.click()
    assert result.value.status == 201
    expect(page.get_by_role("article")).to_have_count(2)
    expect(page.get_by_role("article").filter(has_text="Pull Day")).to_be_in_viewport()
    page.reload()
    saved = page.get_by_role("article").filter(has_text="Pull Day")
    rows = saved.get_by_role("listitem")
    expect(rows).to_have_count(2)
    expect(rows).to_contain_text(["Row", "Cable curl"])
    expect(rows).to_contain_text(["3 sets × 10 reps", "2 sets × 8 reps"])
    expect(rows).to_contain_text(["0 kg", "12.5 kg"])
    check_width(page)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 850})
            check_builder(page)
            # Each new browser context starts with its own cookie jar.
            visitor = browser.new_page()
            visitor.goto(SITE + "/routines")
            expect(visitor.get_by_role("article")).to_have_count(1)
            expect(visitor.get_by_role("article")).to_contain_text("Push Day")
            visitor.close()
            page.close()
            print(f"Routine creation and isolation passed at {width}px")
        browser.close()
