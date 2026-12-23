"""Run against the local API on 8000 and Next.js on 3036, using fresh demo cookies."""

import os

from playwright.sync_api import Page, expect, sync_playwright


SITE = "http://127.0.0.1:3036"
PLANS = SITE + "/api/plans"
WEEKLY = SITE + "/api/progress/weekly"


def check_controls(page: Page):
    page.goto(SITE)
    page.get_by_role("link", name="Start workout").click()
    form = page.get_by_role("form", name="Push Day")
    expect(form.get_by_role("checkbox")).to_have_count(3)

    # The two bench sets must be identifiable and selectable independently.
    first = form.get_by_role("checkbox", name="Set 1 Bench press")
    second = form.get_by_role("checkbox", name="Set 2 Bench press")
    first.press("Space")
    expect(first).to_be_checked()
    expect(second).not_to_be_checked()
    page.keyboard.press("Tab")
    reps = form.get_by_label("Set 1 Bench press Reps")
    expect(reps).to_be_focused()
    reps.fill("8")
    weight = form.get_by_label("Set 1 Bench press Weight (kg)")
    weight.fill("75")
    expect(form.get_by_label("Set 2 Bench press Weight (kg)")).to_have_value("25")
    form.get_by_role("button", name="Reset sets").press("Enter")
    expect(form.locator(":checked")).to_have_count(0)
    expect(reps).to_have_value("10")
    expect(weight).to_have_value("20")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def check_independent_edits(page: Page):
    # Same name, different targets. Always start the card that includes Cable curl.
    row = {"exercise": "Row", "sets": 1, "reps": 10, "weight": 60}
    curl = {"exercise": "Cable curl", "sets": 2, "reps": 8, "weight": 8.5}
    for exercises in ([row], [row, curl]):
        result = page.request.post(PLANS, data={"name": "Pull Day", "exercises": exercises})
        assert result.status == 201
    original = page.request.get(PLANS).json()
    totals = page.request.get(WEEKLY).json()
    page.goto(SITE + "/routines")
    routine = page.get_by_role("article", name="Pull Day").filter(has_text="Cable curl")
    start = routine.get_by_role("link", name="Start workout")
    start.click()
    expect(page.get_by_role("form", name="Pull Day")).to_be_visible()

    weight = page.get_by_label("Set 2 Cable curl Weight (kg)")
    reps = page.get_by_label("Set 2 Cable curl Reps")
    checkbox = page.get_by_role("checkbox", name="Set 2 Cable curl")
    weight.fill("12")
    reps.fill("11")
    checkbox.check()
    expect(page.get_by_label("Set 3 Cable curl Weight (kg)")).to_have_value("8.5")
    expect(page.get_by_role("status")).to_have_text("1 of 3 sets checked")

    # These tabs share the demo cookie, but only one owns the edits.
    other = page.context.new_page()
    other.goto(page.url)
    expect(other.get_by_label("Set 2 Cable curl Weight (kg)")).to_have_value("8.5")
    expect(other.get_by_label("Set 2 Cable curl Reps")).to_have_value("8")
    expect(weight).to_have_value("12")
    other.close()

    page.reload()
    expect(weight).to_have_value("8.5")
    expect(reps).to_have_value("8")
    expect(checkbox).not_to_be_checked()
    weight.fill("15")
    checkbox.check()
    page.get_by_role("link", name="Cancel workout").click()
    start.click()
    expect(weight).to_have_value("8.5")
    expect(checkbox).not_to_be_checked()
    assert page.request.get(PLANS).json() == original
    assert page.request.get(WEEKLY).json() == totals


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        context = browser.new_context()
        page = context.new_page()
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 850})
            check_controls(page)
            print(f"Workout controls passed at {width}px")
        check_independent_edits(page)
        print("Two Pull Days, separate tabs, refresh, cancel and unchanged totals passed")
        context.close()
        browser.close()
