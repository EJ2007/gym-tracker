"use client";

import Link from "next/link";
import { useEffect } from "react";
import { ArrowRight, Plus } from "lucide-react";
import { Routine } from "../workouts";
import type { Plan } from "./plans";
import { usePlans } from "./use-plans";

function Targets({ plan, featured = false }: { plan: Plan; featured?: boolean }) {
  return (
    <article id={`routine-${plan.id}`} aria-labelledby={`name-${plan.id}`} tabIndex={-1}
      className="panel min-w-0 scroll-mt-6 p-5 target:border-accent sm:p-7">
      <h2 id={`name-${plan.id}`} className="wrap-anywhere">{plan.name}</h2>
      <ol className="mt-3 divide-y divide-line">
        {plan.exercises.map((item, index) => (
          <li key={index} className="flex items-center gap-3 py-3 text-sm font-bold last:pb-0">
            <span aria-hidden="true" className="grid size-8 shrink-0 place-items-center rounded-xl bg-ice text-accent">
              {index + 1}
            </span>
            <div className="min-w-0 flex-1 wrap-anywhere">
              {item.exercise}
              <p className="mt-0.5 text-xs font-semibold text-muted">
                {item.sets} {item.sets === 1 ? "set" : "sets"} × {item.reps} {item.reps === 1 ? "rep" : "reps"}
              </p>
            </div>
            <span className="max-w-1/3 text-right wrap-anywhere">{item.weight} kg</span>
          </li>
        ))}
      </ol>
      {!featured && (
        <Link href={`/workout?plan=${plan.id}`} className="action mt-5 w-full bg-ice text-sm hover:bg-blue-100">
          Start workout <ArrowRight size={18} />
        </Link>
      )}
    </article>
  );
}

export default function Routines() {
  const { plans, status, reload } = usePlans();

  // Wait for the GET response before moving to the newly saved card.
  useEffect(() => {
    if (status === "ready" && location.hash.startsWith("#routine-")) {
      document.getElementById(location.hash.slice(1))?.focus();
    }
  }, [status]);

  // New demo sessions always start with the Push Day preview.
  const [featured, ...created] = plans;
  return (
    <>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h1>Routines</h1>
        <Link href="/routines/new"
          className="flex min-h-12 items-center gap-2 rounded-xl bg-accent px-4 text-sm font-extrabold text-white hover:bg-blue-700">
          <Plus size={18} /> New routine
        </Link>
      </div>
      {status === "loading" && <p role="status">Loading routines…</p>}
      {status === "error" && (
        <div className="panel flex flex-wrap items-center justify-between gap-4 p-5">
          <p role="alert">We couldn’t load your routines.</p>
          <button type="button" className="action bg-ice" onClick={reload}>Try again</button>
        </div>
      )}
      {status === "ready" && (
        <div className="grid gap-5 lg:grid-cols-2">
          {!featured && <p>You haven’t created any routines yet.</p>}
          {featured && (
            <>
              <Routine />
              <Targets plan={featured} featured />
            </>
          )}
          {created.map(plan => <Targets key={plan.id} plan={plan} />)}
        </div>
      )}
    </>
  );
}
