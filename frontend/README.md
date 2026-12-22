# Gym Tracker dashboard

The [weekly summary](app/weekly-summary.tsx) requests the current Toronto
week from FastAPI. A new demo session shows zero workouts, kg and minutes.
The Routines page lists saved plans for that session. History and the Push Day
workout preview still use [sample data](app/sample.ts). Checking a set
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

Next.js forwards `/api/progress/weekly` and `/api/plans` to `127.0.0.1:8000` so the browser
can send the demo cookie with each request. If the API is offline, the
dashboard shows **Try again**. Start the API and retry to load the totals.

## Create a routine

Open [Routines](http://127.0.0.1:3000/routines) and select **New routine**.
Enter a fictional routine name. Choose a suggestion or type your own exercise.
Set the targets in sets, reps and kg. Use **Add exercise** for another row.
**Save routine** returns to the list and highlights the saved card.
Refresh to check the order. Try a blank name and confirm no new card appears.

The demo session lasts one hour from creation and ends on API restart.
Only the featured Push Day workout has a start preview so far.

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

With both servers running, use Python with Playwright and Chromium installed
from the project root to check the routine builder in fresh browser contexts.

```sh
python tests/check_routines.py
```

## Check the weekly cards with simulated responses

Keep the production build running on port 3036. From the project root in
another terminal, use Python with Playwright and Chromium installed.

```sh
python tests/check_weekly_dashboard.py
```

This separate check intercepts weekly requests in Chromium. It covers loading,
a server error, an incomplete reply, keyboard retry, an empty week and a 400 kg
week without needing a database or running API.
