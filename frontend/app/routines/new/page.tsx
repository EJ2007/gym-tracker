"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState, type FormEvent } from "react";
import { ArrowLeft, Plus, Trash2 } from "lucide-react";
import { isPlan, type Exercise } from "../plans";

const suggestions = [
  "Bench press", "Chest fly", "Curl", "Deadlift", "Lat pulldown", "Leg press",
  "Pull up", "Push up", "Row", "Shoulder press", "Squat",
];

const inputStyle = "mt-1.5 block w-full min-w-0 rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-base font-medium text-ink";

// FastAPI identifies the field by its position in the submitted exercises.
function validationMessage(detail: unknown) {
  if (!Array.isArray(detail)) return "Check your routine and try again.";
  const field = detail[0]?.loc;
  if (field?.[1] === "name") return "Enter a routine name.";
  if (field?.[1] === "exercises" && typeof field[2] === "number") {
    return `Exercise ${field[2] + 1} — check the ${field[3]} field.`;
  }
  return "Check the exercise names and targets.";
}

export default function NewRoutine() {
  const router = useRouter();
  // Stable keys keep the right input values when an earlier exercise is removed.
  const [rows, setRows] = useState([1]);
  const nextId = useRef(2);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function addExercise() {
    const id = nextId.current++;
    setRows([...rows, id]);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving) return;
    const fields = new FormData(event.currentTarget);
    const name = String(fields.get("name")).trim();
    if (!name) {
      setError("Enter a routine name.");
      return;
    }

    const exercises: Exercise[] = [];
    for (const id of rows) {
      const exercise = String(fields.get(`exercise-${id}`)).trim();
      if (!exercise) {
        setError(`Enter a name for exercise ${exercises.length + 1}.`);
        return;
      }
      exercises.push({
        exercise,
        sets: Number(fields.get(`sets-${id}`)),
        reps: Number(fields.get(`reps-${id}`)),
        weight: Number(fields.get(`weight-${id}`)),
      });
    }

    setError("");
    setSaving(true);
    try {
      const response = await fetch("/api/plans", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, exercises }),
      });
      if (response.status === 422) {
        const problem = await response.json();
        setSaving(false);
        setError(validationMessage(problem.detail));
        return;
      }
      if (response.status !== 201) throw new Error("Save failed");
      const saved: unknown = await response.json();
      if (!isPlan(saved)) throw new Error("Invalid saved routine");
      // Replace the form in browser history so Back cannot resubmit a saved draft.
      router.replace(`/routines#routine-${saved.id}`);
    } catch {
      setSaving(false);
      setError("Couldn’t confirm the save. Your entries are still here.");
    }
  }

  return (
    <div className="mx-auto max-w-4xl">
      <Link href="/routines" className="mb-4 inline-flex items-center gap-2 py-2 text-sm font-bold text-accent hover:underline">
        <ArrowLeft size={16} /> Back to routines
      </Link>
      <h1 id="builder-title">New routine</h1>
      <p className="mt-2 text-sm font-medium text-muted">Routines are saved for this demo session only.</p>
      <form onSubmit={save} className="panel mt-6 p-4 sm:p-7" aria-labelledby="builder-title">
        <fieldset disabled={saving} className="min-w-0 space-y-5 text-sm font-bold text-muted">
          <label className="block max-w-lg">
            Routine name
            <input name="name" autoFocus required placeholder="e.g. Pull Day" className={inputStyle} />
          </label>
          <datalist id="exercise-names">
            {suggestions.map(name => <option key={name} value={name} />)}
          </datalist>
          {rows.map((id, index) => (
            <fieldset key={id} className="relative min-w-0 rounded-2xl bg-slate-50 p-3 sm:p-5">
              <legend className="sr-only">Exercise {index + 1}</legend>
              <div className="grid grid-cols-3 items-end gap-2 sm:grid-cols-[2fr_1fr_1fr_1fr] sm:gap-4 sm:pr-12">
                <label className="col-span-3 sm:col-span-1">
                  Exercise {index + 1}
                  <input name={`exercise-${id}`} autoFocus={id > 1} required list="exercise-names"
                    placeholder="Type or choose" className={inputStyle} />
                </label>
                <label>Sets
                  <input name={`sets-${id}`} required type="number" min="1" defaultValue="3" className={inputStyle} />
                </label>
                <label>Reps
                  <input name={`reps-${id}`} required type="number" min="1" defaultValue="10" className={inputStyle} />
                </label>
                <label>kg
                  <input name={`weight-${id}`} required type="number" step="any" min="0" defaultValue="0" className={inputStyle} />
                </label>
              </div>
              {rows.length > 1 && (
                <button type="button" aria-label={`Remove exercise ${index + 1}`}
                  onClick={() => setRows(rows.filter(row => row !== id))}
                  className="absolute top-0 right-1 grid size-10 place-items-center rounded-xl hover:bg-red-50 hover:text-red-700 sm:top-auto sm:right-4 sm:bottom-6">
                  <Trash2 size={18} />
                </button>
              )}
            </fieldset>
          ))}
          <button type="button" onClick={addExercise} className="flex min-h-11 items-center gap-2 text-accent hover:underline">
            <Plus size={18} /> Add exercise
          </button>
          {error && <p role="alert" className="text-red-700">{error}</p>}
          <div className="flex flex-wrap justify-end gap-3 border-t border-line pt-5">
            <button type="button" onClick={() => router.replace("/routines")} className="min-h-12 px-3 hover:text-ink">Cancel</button>
            <button type="submit" className="min-h-12 rounded-xl bg-accent px-5 font-extrabold text-white hover:bg-blue-700 disabled:opacity-60">
              {saving ? "Saving…" : "Save routine"}
            </button>
          </div>
        </fieldset>
      </form>
    </div>
  );
}
