"use client";

import { useState } from "react";
import { api } from "@/shared/api/client";

type Task = { day: string; topic: string; task: string };

const card = "rounded-2xl border border-indigo-500/30 bg-white/5 p-6 shadow-[0_0_60px_rgba(99,102,241,0.3)]";
const button = "rounded-lg bg-indigo-500/40 px-5 py-2 transition hover:scale-105 hover:bg-indigo-500/60 disabled:opacity-50";

export default function PlannerPage() {
  const [tasks, setTasks] = useState<Task[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");

  // Ask the agent for a proposal (nothing is saved yet)
  async function propose() {
    setLoading(true);
    setError("");
    setSaved(false);
    try {
      const data = await api("/api/planner/proposal");
      setTasks(data.tasks);
    } catch (e) {
      setError((e as Error).message);
    }
    setLoading(false);
  }

  // Change the text of one task
  function edit(i: number, text: string) {
    setTasks(tasks!.map((t, n) => (n === i ? { ...t, task: text } : t)));
  }

  // Remove one task
  function remove(i: number) {
    setTasks(tasks!.filter((_, n) => n !== i));
  }

  // Save the plan the user approved
  async function approve() {
    setError("");
    try {
      await api("/api/planner/approve", { method: "POST", body: JSON.stringify({ tasks }) });
      setSaved(true);
      setTasks(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  // The days that have tasks, in date order
  const days = tasks ? [...new Set(tasks.map((t) => t.day))].sort() : [];

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
        Planner
      </h1>

      {!tasks && (
        <div className={card}>
          <button onClick={propose} disabled={loading} className={button}>
            {loading ? "The planner is thinking..." : "Make my plan"}
          </button>
          {loading && <div className="mt-4 h-24 animate-pulse rounded-lg bg-white/10" />}
          {saved && <p className="fade-up mt-4 text-green-300">Plan saved!</p>}
        </div>
      )}

      {tasks && tasks.length === 0 && <p className="text-slate-300">The plan has no tasks left.</p>}

      {days.map((day) => (
        <div key={day} className={`fade-up ${card}`}>
          <p className="mb-3 font-semibold text-indigo-300">{day}</p>
          {tasks!.map(
            (t, i) =>
              t.day === day && (
                <div key={i} className="mb-3 flex items-center gap-3">
                  <span className="w-32 shrink-0 text-sm text-slate-400">{t.topic}</span>
                  <input
                    value={t.task}
                    onChange={(e) => edit(i, e.target.value)}
                    className="w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2 outline-none focus:border-indigo-400"
                  />
                  <button onClick={() => remove(i)} className="text-slate-400 hover:text-red-300">
                    ✕
                  </button>
                </div>
              ),
          )}
        </div>
      ))}

      {tasks && tasks.length > 0 && (
        <div className="flex gap-3">
          <button onClick={approve} className={button}>
            Approve plan
          </button>
          <button onClick={propose} className={button}>
            Try again
          </button>
        </div>
      )}

      {error && <p className="text-red-300">{error}</p>}
    </div>
  );
}