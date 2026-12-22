export type Exercise = {
  exercise: string;
  sets: number;
  reps: number;
  weight: number;
};

export type Plan = {
  id: number;
  name: string;
  exercises: Exercise[];
};

// A partial reply should show a retry message instead of breaking the routine cards.
export function isPlan(value: unknown): value is Plan {
  if (!value || typeof value !== "object") return false;
  const plan = value as Partial<Plan>;
  if (!Number.isSafeInteger(plan.id) || typeof plan.name !== "string") return false;
  if (!Array.isArray(plan.exercises) || plan.exercises.length === 0) return false;
  for (const row of plan.exercises) {
    if (typeof row?.exercise !== "string" || !Number.isFinite(row.weight)) return false;
    if (!Number.isSafeInteger(row.sets) || !Number.isSafeInteger(row.reps)) return false;
  }
  return true;
}
