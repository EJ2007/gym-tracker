"use client";

import { useEffect, useState } from "react";
import { CalendarDays, Clock3, Dumbbell, Weight } from "lucide-react";

type WeeklyProgress = {
  workouts: number;
  volume_kg: number;
  duration_seconds: number;
};

type WeekState =
  | { status: "loading" }
  | { status: "error" }
  | { status: "ready"; dates: string; progress: WeeklyProgress };

function WeeklyTotals({ progress }: { progress: WeeklyProgress }) {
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

// Use Toronto's calendar date even when the visitor's device is in another time zone.
function currentWeek() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/Toronto", year: "numeric", month: "2-digit", day: "2-digit",
  }).formatToParts(new Date());
  const year = parts.find(part => part.type === "year")?.value;
  const month = parts.find(part => part.type === "month")?.value;
  const day = parts.find(part => part.type === "day")?.value;
  const today = `${year}-${month}-${day}`;

  // Work with dates at UTC midnight so daylight-saving changes cannot shift the label.
  const monday = new Date(today + "T00:00:00Z");
  const daysSinceMonday = (monday.getUTCDay() + 6) % 7;
  monday.setUTCDate(monday.getUTCDate() - daysSinceMonday);
  const sunday = new Date(monday);
  sunday.setUTCDate(monday.getUTCDate() + 6);

  const formatter = new Intl.DateTimeFormat("en-CA", {
    timeZone: "UTC", month: "short", day: "numeric", year: "numeric",
  });
  return { today, dates: formatter.formatRange(monday, sunday) };
}

// A broken response must never look like a successful empty week.
function isWeeklyProgress(data: unknown): data is WeeklyProgress {
  if (!data || typeof data !== "object") return false;
  const progress = data as Partial<WeeklyProgress>;
  if (!Number.isInteger(progress.workouts)) return false;
  const totals = [progress.workouts, progress.volume_kg, progress.duration_seconds];
  for (const value of totals) {
    if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return false;
  }
  return true;
}

export function WeeklySummary() {
  const [week, setWeek] = useState<WeekState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadWeek() {
      try {
        const { today, dates } = currentWeek();
        const response = await fetch(`/api/progress/weekly?date=${today}`, {
          cache: "no-store",
          signal: controller.signal,
        });
        if (!response.ok) throw new Error("Weekly request failed");
        const progress: unknown = await response.json();
        if (!isWeeklyProgress(progress)) throw new Error("Invalid weekly totals");
        setWeek({ status: "ready", dates, progress });
      } catch {
        if (!controller.signal.aborted) setWeek({ status: "error" });
      }
    }

    loadWeek();
    // Cancel an unfinished request when the visitor leaves the dashboard.
    return () => controller.abort();
  }, [attempt]);

  function retry() {
    setWeek({ status: "loading" });
    setAttempt(attempt + 1);
  }

  return (
    <section aria-labelledby="weekly-title">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2 sm:mb-7">
        <h1 id="weekly-title">This week</h1>
        {week.status === "ready" && (
          <p className="flex items-center gap-2 text-xs font-semibold text-muted sm:text-sm">
            <CalendarDays size={16} />{week.dates}
          </p>
        )}
      </div>
      {week.status === "loading" && (
        <p role="status" className="panel px-5 py-10 text-center font-semibold text-muted">
          Loading weekly progress…
        </p>
      )}
      {week.status === "error" && (
        <div className="panel flex flex-wrap items-center justify-between gap-4 p-5">
          <p role="alert" className="font-semibold">We couldn’t load this week’s progress.</p>
          <button type="button" onClick={retry} className="action bg-ice hover:bg-blue-100">
            Try again
          </button>
        </div>
      )}
      {week.status === "ready" && <WeeklyTotals progress={week.progress} />}
    </section>
  );
}
