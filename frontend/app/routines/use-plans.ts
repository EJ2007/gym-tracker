import { useEffect, useState } from "react";
import { isPlan, type Plan } from "./plans";

// Both pages read the routines for the visitor's current demo cookie.
export function usePlans() {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadPlans() {
      try {
        const response = await fetch("/api/plans", { cache: "no-store", signal: controller.signal });
        if (!response.ok) throw new Error("Could not load routines");
        const data: unknown = await response.json();
        if (!Array.isArray(data) || !data.every(isPlan)) throw new Error("Invalid routine list");
        setPlans(data);
        setStatus("ready");
      } catch {
        if (!controller.signal.aborted) setStatus("error");
      }
    }

    loadPlans();
    return () => controller.abort();
  }, [refresh]);

  function reload() {
    setStatus("loading");
    setRefresh(refresh + 1);
  }

  return { plans, status, reload };
}
