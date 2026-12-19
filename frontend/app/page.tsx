import Link from "next/link";
import { CalendarDays, Clock3, Dumbbell, Weight } from "lucide-react";
import { Routine, RecentWorkouts } from "./workouts";
import { week } from "./sample";

function WeeklyTotals({ progress }: { progress: typeof week }) {
  // Keep seconds in the weekly data and convert to minutes only for display.
  const metrics = [
    { label: "Workouts", value: progress.workouts, icon: Dumbbell, unit: "" },
    { label: "Volume", value: progress.volume_kg, icon: Weight, unit: "kg" },
    { label: "Duration", value: progress.duration_seconds / 60, icon: Clock3, unit: "min" },
  ];
  return (
    <dl className="grid grid-cols-3 gap-1.5 sm:gap-5">
      {metrics.map(({ label, value, unit, icon: Icon }) => (
        <div key={label} className="panel min-w-0 rounded-2xl px-1 py-4 text-center sm:rounded-3xl sm:p-6 sm:text-left">
          <dt className="flex flex-col items-center gap-1.5 text-xs font-bold text-muted sm:flex-row sm:gap-3 sm:text-base">
            <span className="rounded-xl bg-ice p-2 text-accent sm:p-3"><Icon size={20} /></span>
            {label}
          </dt>
          <dd className="mt-1 text-[clamp(1.125rem,5.5vw,2.25rem)] font-extrabold tracking-tight wrap-anywhere sm:mt-2">
            {value.toLocaleString("en-CA")} <span className="text-xs font-bold text-muted sm:text-lg">{unit}</span>
          </dd>
        </div>
      ))}
    </dl>
  );
}

export default function Dashboard() {
  return (
    <>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2 sm:mb-7">
        <h1>This week</h1>
        <p className="flex items-center gap-2 text-xs font-semibold text-muted sm:text-sm">
          <CalendarDays size={16} />{week.dates}
        </p>
      </div>
      <WeeklyTotals progress={week} />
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
