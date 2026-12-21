"""Run against the local dashboard on port 3036. All weekly replies are simulated."""

import os
from datetime import datetime

from playwright.sync_api import Page, Route, expect, sync_playwright


DASHBOARD = "http://127.0.0.1:3036"
EMPTY = {"workouts": 0, "volume_kg": 0, "duration_seconds": 0}
COMPLETED = {"workouts": 1, "volume_kg": 400, "duration_seconds": 1800}


def check_week(page: Page):
    # It's Monday in Tokyo, but the dashboard should still request Sunday in Toronto.
    page.clock.set_fixed_time(datetime.fromisoformat("2026-12-21T04:59:00+00:00"))
    summary = page.get_by_role("region", name="This week")
    totals = summary.locator("dd")

    def check_loading_then_fail(route: Route):
        expect(summary.get_by_role("status")).to_be_visible()
        expect(totals).to_have_count(0)
        route.fulfill(status=503)

    weekly = "**/api/progress/weekly*"
    page.route(weekly, check_loading_then_fail, times=1)
    with page.expect_request(weekly) as first:
        page.goto(DASHBOARD)
    assert first.value.method == "GET"
    assert first.value.url == f"{DASHBOARD}/api/progress/weekly?date=2026-12-20"

    # Both HTTP errors and incomplete data should offer a retry instead of zero totals.
    retry = summary.get_by_role("button", name="Try again")
    for reply in ({"workouts": 0}, EMPTY):
        expect(summary.get_by_role("alert")).to_be_visible()
        expect(totals).to_have_count(0)
        page.route(weekly, lambda route: route.fulfill(json=reply), times=1)
        with page.expect_response(weekly):
            retry.press("Enter")

    expect(totals).to_have_text(["0", "0 kg", "0 min"])
    expect(summary).to_contain_text("Dec 14–20, 2026")
    expect(summary).not_to_contain_text("No workouts yet")
    expect(page.get_by_role("link", name="Start workout")).to_be_visible()

    page.route(weekly, lambda route: route.fulfill(json=COMPLETED))
    page.reload()
    expect(totals).to_have_text(["1", "400 kg", "30 min"])
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        for width in (320, 390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 850}, timezone_id="Asia/Tokyo")
            check_week(page)
            page.close()
            print(f"Weekly dashboard passed at {width}px")
        browser.close()
