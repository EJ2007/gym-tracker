# Gym Tracker dashboard

The Next.js app uses a fixed sample week in [app/sample.ts](app/sample.ts).
The week of December 14–20, 2026 starts empty. The most recent workout
is Leg Day on December 11. Set checks are for preview only. They do not
write to a database or update the totals.

## Run locally

Use Node.js 20.9 or newer and npm. From the project root, run

```sh
cd frontend
npm ci
npm run dev
```

Open [the development server](http://127.0.0.1:3000). Stop it with Ctrl+C.
Run `npm ci` on a fresh checkout or when the lockfile changes.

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
