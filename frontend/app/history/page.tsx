import { RecentWorkouts } from "../workouts";

export default function History() {
  return (
    <>
      <h1 className="mb-6">History</h1>
      <section className="panel max-w-2xl px-6 py-3">
        <h2 className="py-2">December 2026</h2>
        <RecentWorkouts />
      </section>
    </>
  );
}
