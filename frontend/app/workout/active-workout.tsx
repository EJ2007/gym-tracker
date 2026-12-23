import Link from "next/link";
import { useState } from "react";
import { RotateCcw } from "lucide-react";
import type { Plan } from "../routines/plans";

type WorkoutSet = {
  exercise: string;
  reps: string;
  weight: string;
  checked: boolean;
};

// Expand repeated sets into separate rows without allocating a huge routine all at once.
const batchSize = 50;

function copySets(plan: Plan, limit: number) {
  const rows: WorkoutSet[] = [];
  for (const target of plan.exercises) {
    for (let i = 0; i < target.sets; i++) {
      if (rows.length === limit) return rows;
      rows.push({
        exercise: target.exercise,
        reps: String(target.reps),
        weight: String(target.weight),
        checked: false,
      });
    }
  }
  return rows;
}

const inputStyle = "mt-1 w-full min-w-0 rounded-xl border border-slate-300 bg-white px-2 py-2.5 text-center text-base font-bold text-ink invalid:border-red-600";

export default function ActiveWorkout({ plan }: { plan: Plan }) {
  // Only this open workout owns the edits. A refresh starts again from the saved targets.
  const [sets, setSets] = useState(() => copySets(plan, batchSize));
  const total = plan.exercises.reduce((sum, row) => sum + row.sets, 0);
  const checked = sets.filter(row => row.checked).length;

  function editSet(index: number, changes: Partial<WorkoutSet>) {
    setSets(current => {
      const updated = [...current];
      updated[index] = { ...current[index], ...changes };
      return updated;
    });
  }

  function showMore() {
    const next = copySets(plan, sets.length + batchSize);
    setSets([...sets, ...next.slice(sets.length)]);
  }

  return (
    <>
      <h1 id="workout-title" className="mt-4 wrap-anywhere">{plan.name}</h1>
      <p id="draft-note" className="mt-2 text-sm text-muted">
        Changes apply to this workout only. Refresh or cancel to discard them.
      </p>
      <form aria-labelledby="workout-title" aria-describedby="draft-note" autoComplete="off"
        onSubmit={event => event.preventDefault()} className="panel mt-6 overflow-hidden">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line bg-ice px-4 py-2 text-sm font-bold text-accent sm:px-6">
          <span role="status">{checked} of {total} sets checked</span>
          <button type="button" onClick={() => setSets(copySets(plan, sets.length))}
            className="flex min-h-11 items-center gap-2 rounded-md hover:underline">
            <RotateCcw size={16} /> Reset sets
          </button>
        </div>
        <div className="divide-y divide-line px-4 sm:px-6">
          {sets.map((row, index) => {
            const label = `Set ${index + 1} ${row.exercise}`;
            return (
              <div key={index} className="grid grid-cols-2 items-center gap-3 py-4 sm:grid-cols-[1fr_6rem_6rem]">
                <label className="col-span-2 flex min-h-11 cursor-pointer items-center gap-3 font-bold has-checked:text-accent sm:col-span-1">
                  <input type="checkbox" className="size-6 shrink-0 accent-accent" checked={row.checked}
                    onChange={event => editSet(index, { checked: event.target.checked })} />
                  <span className="min-w-0 wrap-anywhere">
                    <span className="block text-xs font-semibold text-muted">Set {index + 1}</span>
                    {row.exercise}
                  </span>
                </label>
                <label className="text-xs font-bold text-muted">
                  <span className="sr-only">{label} </span>Reps
                  <input type="number" inputMode="numeric" min="1" required className={inputStyle}
                    value={row.reps} onChange={event => editSet(index, { reps: event.target.value })} />
                </label>
                <label className="text-xs font-bold text-muted">
                  <span className="sr-only">{label} </span>Weight (kg)
                  <input type="number" inputMode="decimal" min="0" step="any" required className={inputStyle}
                    value={row.weight} onChange={event => editSet(index, { weight: event.target.value })} />
                </label>
              </div>
            );
          })}
        </div>
        {sets.length < total && (
          <button type="button" onClick={showMore} className="action w-full">Show more sets</button>
        )}
      </form>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm text-muted">This preview doesn’t log a completed workout.</p>
        <Link replace href="/routines" className="action border border-line text-sm">Cancel workout</Link>
      </div>
    </>
  );
}
