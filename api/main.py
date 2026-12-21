from collections.abc import Iterator
from contextlib import asynccontextmanager
from datetime import date, datetime
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response

from api.demo import SESSION_SECONDS, DemoFullError, DemoSession, DemoSessionStore


COOKIE_NAME = "gym_demo"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # One store lives until the API shuts down, even across many browser requests.
    sessions = DemoSessionStore()
    try:
        yield {"demo_sessions": sessions}
    finally:
        sessions.close()


app = FastAPI(title="Gym Tracker", lifespan=lifespan)


def get_demo_session(request: Request, response: Response) -> Iterator[DemoSession]:
    """Only routes that request this dependency create a demo database."""
    sessions = request.state.demo_sessions
    cookie = request.cookies.get(COOKIE_NAME, "")
    try:
        with sessions.visit(cookie) as (token, session):
            if token != cookie:
                response.set_cookie(
                    COOKIE_NAME,
                    token,
                    max_age=SESSION_SECONDS,
                    path="/api",
                    httponly=True,
                    samesite="lax",
                    secure=request.url.scheme == "https",
                )
            response.headers["Cache-Control"] = "private, no-store"
            yield session
    except DemoFullError as error:
        raise HTTPException(status_code=503, detail="Demo is full. Try again later.") from error


@app.get("/api/health")
def health() -> dict[str, str]:
    """Report that the API is running without opening a database."""
    return {"status": "ok"}


def get_week_date(date_text: str | None = Query(default=None, alias="date")) -> date:
    if date_text is None:
        return datetime.now(ZoneInfo("America/Toronto")).date()

    try:
        reference = date.fromisoformat(date_text)
    except ValueError:
        raise HTTPException(422, "date must be a valid calendar date in YYYY-MM-DD format.")

    # Python also accepts compact dates and ISO week numbers. Keep the API unambiguous.
    if reference.isoformat() != date_text:
        raise HTTPException(422, "date must use YYYY-MM-DD format.")
    days_until_next_monday = 7 - reference.weekday()
    if (date.max - reference).days < days_until_next_monday:
        raise HTTPException(422, "date is too late to calculate the following Monday.")
    return reference


@app.get("/api/progress/weekly")
def weekly_progress(
    # Reject invalid dates before allocating a visitor's temporary database.
    reference: date = Depends(get_week_date),
    session: DemoSession = Depends(get_demo_session),
) -> dict[str, int | float]:
    return session.weekly_progress(reference)
