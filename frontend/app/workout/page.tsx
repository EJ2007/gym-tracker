import Link from "next/link";
import { ArrowLeft, RotateCcw } from "lucide-react";
import { pushDay } from "../sample";

// The browser tracks these checkboxes so Reset sets can clear them without a server call.
export default function Workout() {
  return (
    <div className="mx-auto max-w-xl">
      <Link className="inline-flex items-center gap-2 py-2 text-sm font-bold text-accent" href="/">
        <ArrowLeft size={16} /> Back to dashboard
      </Link>
      <h1 className="mt-4">{pushDay.name}</h1>
      <p className="mt-2 text-sm text-muted">Try checking off a set. This preview won’t save or change your weekly totals.</p>
      <form className="panel mt-6 divide-y divide-line px-5">
        {pushDay.sets.map(({ name, reps, kg }, i) => (
          <label className="flex cursor-pointer items-center gap-3 py-5 font-bold has-checked:text-accent" key={i}>
            <input type="checkbox" className="size-6 shrink-0 accent-accent" />
            {name}
            <span className="ml-auto text-sm">{reps} × {kg} kg</span>
          </label>
        ))}
        <button type="reset" className="flex w-full items-center justify-center gap-2 py-4 font-bold text-accent">
          <RotateCcw size={16} /> Reset sets
        </button>
      </form>
    </div>
  );
}
