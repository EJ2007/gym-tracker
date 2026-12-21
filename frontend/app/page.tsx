import Link from "next/link";
import { Routine, RecentWorkouts } from "./workouts";
import { WeeklySummary } from "./weekly-summary";

export default function Dashboard() {
  return (
    <>
      <WeeklySummary />
      <div className="mt-5 grid gap-5 lg:grid-cols-[1.2fr_1fr]">
        <Routine />
        <section className="panel px-5 pb-2 sm:px-7">
          <div className="flex flex-wrap items-center justify-between gap-2 pt-5 pb-2">
            <h2>Recent workouts</h2>
            <Link href="/history" className="py-2 text-sm font-bold text-accent hover:underline">View all →</Link>
          </div>
          <RecentWorkouts />
        </section>
      </div>
    </>
  );
}
