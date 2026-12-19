// A fixed Toronto week. Keep this snapshot separate from the local Streamlit data.
export const week = {
  dates: "Dec 14–20, 2026",
  workouts: 0,
  volume_kg: 0,
  duration_seconds: 0,
};

export const pushDay = {
  name: "Push Day",
  sets: [
    { name: "Bench press", reps: 10, kg: 20 },
    { name: "Bench press", reps: 8, kg: 25 },
    { name: "Row", reps: 5, kg: 30 },
  ],
};

export const recent = [
  {
    date: "Dec 11", name: "Leg Day", minutes: 25, kg: 600,
    sets: [{ name: "Squat", reps: 10, kg: 60 }],
  },
  {
    date: "Dec 9", name: "Pull Day", minutes: 35, kg: 480,
    sets: [{ name: "Row", reps: 8, kg: 30 }, { name: "Pulldown", reps: 8, kg: 30 }],
  },
  {
    date: "Dec 7", name: pushDay.name, minutes: 30, kg: 400,
    // The skipped Row exercise contributes nothing to the 400 kg total.
    sets: pushDay.sets.slice(0, 2),
  },
];
