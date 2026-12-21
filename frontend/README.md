# Gym Tracker dashboard

The [weekly summary](app/weekly-summary.tsx) requests the current Toronto
week from FastAPI. A new demo session shows zero workouts, kg and minutes.
Routines and history still use [sample data](app/sample.ts). Checking a set
doesn't save a workout or change the totals yet.

## Run locally

Start the [local API](../api/README.md) on port 8000. In a second terminal
with Node.js 20.9 or newer and npm, run these commands from the project root.

```sh
cd frontend
npm ci
npm run dev
```

Open [the development server](http://127.0.0.1:3000). Stop it with Ctrl+C.
Run `npm ci` on a fresh checkout or when the lockfile changes.

Next.js forwards `/api/progress/weekly` to `127.0.0.1:8000` so the browser
can send the demo cookie with each request. If the API is offline, the
dashboard shows **Try again**. Start the API and retry to load the totals.

## Check the production build

From `frontend/`, run

```sh
npm run typecheck
npm run build
npm run start -- --port 3036
```

Open [the local build](http://127.0.0.1:3036) at phone width. Look for
one **Start workout** link on the dashboard. Use Tab and Enter to open
Push Day. Check a bench press set, then use **Reset sets**. All three
boxes should be empty again.

## Check the weekly cards with simulated responses

Keep the production build running on port 3036. From the project root in
another terminal, use Python with Playwright and Chromium installed.

```sh
python tests/check_weekly_dashboard.py
```

This separate check intercepts weekly requests in Chromium. It covers loading,
a server error, an incomplete reply, keyboard retry, an empty week and a 400 kg
week without needing a database or running API.
