"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { use } from "react";
import { usePlans } from "../routines/use-plans";
import ActiveWorkout from "./active-workout";

type WorkoutPageProps = {
  searchParams: Promise<{ plan?: string | string[] }>;
};

export default function Workout({ searchParams }: WorkoutPageProps) {
  const { plan: planId } = use(searchParams);
  const { plans, status, reload } = usePlans();

  // The dashboard starts the seeded plan. A specific selection must never fall back to it.
  const selected = planId === undefined
    ? plans[0]
    : plans.find(plan => String(plan.id) === planId);

  return (
    <div className="mx-auto max-w-2xl">
      <Link className="inline-flex items-center gap-2 py-2 text-sm font-bold text-accent" href="/">
        <ArrowLeft size={16} /> Back to dashboard
      </Link>
      {status === "loading" && <p role="status" className="mt-6">Loading workout…</p>}
      {status === "error" && (
        <div className="panel mt-6 p-6">
          <p role="alert">We couldn’t load your workout.</p>
          <button className="action mt-4 bg-ice" onClick={reload}>Try again</button>
        </div>
      )}
      {status === "ready" && !selected && (
        <div className="panel mt-6 p-6">
          <p role="alert">This routine isn’t available in your current demo session.</p>
          <Link className="action mt-4 bg-ice" href="/routines">View routines</Link>
        </div>
      )}
      {status === "ready" && selected && <ActiveWorkout key={selected.id} plan={selected} />}
    </div>
  );
}
