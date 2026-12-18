import { Routine } from "../workouts";
import { pushDay } from "../sample";

export default function Routines() {
  return (
    <>
      <h1 className="mb-6">Routines</h1>
      <div className="grid gap-5 lg:grid-cols-[1.2fr_1fr]">
        <Routine />
        <section className="panel p-6">
          <h2>{pushDay.name} targets</h2>
          <ol className="mt-3 divide-y divide-line">
            {pushDay.sets.map(({ name, reps, kg }, i) => (
              <li key={i} className="flex flex-wrap justify-between gap-2 py-4 text-sm font-bold">
                {name}<span className="text-muted">{reps} × {kg} kg</span>
              </li>
            ))}
          </ol>
        </section>
      </div>
    </>
  );
}
