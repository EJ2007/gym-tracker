from fastapi import FastAPI


app = FastAPI(title="Gym Tracker")


@app.get("/api/health")
def health() -> dict[str, str]:
    """Report that the API is running without opening a database."""
    return {"status": "ok"}
