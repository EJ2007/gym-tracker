import Link from "next/link";
import { ArrowRight, ChevronDown, Layers3 } from "lucide-react";
import { pushDay, recent } from "./sample";

// Count each exercise name once even when the routine has several sets of it.
export function Routine() {
  return (
    <section className="feature relative isolate flex min-h-60 flex-col items-start justify-center overflow-hidden rounded-3xl p-6 text-white sm:p-9">
      <div aria-hidden="true" className="absolute inset-y-0 -right-[4%] -z-10 w-[54%] bg-[url(/dumbbell.svg)] bg-contain bg-right bg-no-repeat max-[370px]:-top-9 max-[370px]:w-[49%] sm:right-0" />
      <p className="flex items-center gap-2 text-xs font-extrabold tracking-widest uppercase">
        <Layers3 size={17} /> Featured routine
      </p>
      <h2 className="mt-5 text-3xl sm:text-4xl">{pushDay.name}</h2>
      <p className="mt-1 text-sm font-medium">{new Set(pushDay.sets.map(set => set.name)).size} exercises · {pushDay.sets.length} sets</p>
      <Link className="action mt-8 text-sm focus-visible:outline-white" href="/workout">
        Start workout <ArrowRight size={18} />
      </Link>
    </section>
  );
}

export function RecentWorkouts() {
  return (
    <div className="divide-y divide-line">
      {recent.map(({ name, date, kg, minutes, sets }) => (
        <details key={date} className="group">
          <summary className="flex items-center gap-3 py-4">
            <span className="flex flex-col items-center rounded-xl bg-[#f2f5fa] px-3 py-1.5 text-base font-extrabold">
              <span className="text-[10px] tracking-wider text-muted uppercase">{date.split(" ")[0]}</span>
              {date.split(" ")[1]}
            </span>
            <span className="flex-1 text-base font-extrabold">
              {name}
              <span className="block text-sm font-medium text-muted">{minutes} min · {kg} kg</span>
            </span>
            <ChevronDown size={18} className="text-muted group-open:rotate-180" />
          </summary>
          <ul className="pb-4 pl-2 text-sm text-muted">
            {sets.map((set, i) => (
              <li key={i} className="flex justify-between py-1">
                <span>{set.name}</span><span>{set.reps} × {set.kg} kg</span>
              </li>
            ))}
          </ul>
        </details>
      ))}
    </div>
  );
}
