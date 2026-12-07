"use client";

import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "@/shared/api/client";

type Data = { topics: { topic: string; score: number }[]; streak: number };

// Shows the streak and a bar chart with the mastery (0 to 100%) of each topic
export default function DashboardPage() {
  const { data, isLoading } = useQuery<Data>({
    queryKey: ["mastery"],
    queryFn: () => api("/api/dashboard/mastery"),
  });

  // Recharts likes plain numbers, so turn 0.65 into 65
  const chart = data?.topics.map((t) => ({ topic: t.topic, percent: Math.round(t.score * 100) })) ?? [];

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
        Dashboard
      </h1>

      {/* Grey pulsing boxes while loading */}
      {isLoading && <div className="h-72 animate-pulse rounded-2xl bg-white/10" />}

      {data && (
        <>
          {/* Streak card */}
          <div className="rounded-2xl border border-fuchsia-500/30 bg-white/5 p-6 shadow-[0_0_40px_rgba(217,70,239,0.25)]">
            <p className="text-sm text-slate-400">Current streak</p>
            <p className="text-4xl font-bold">🔥 {data.streak} {data.streak === 1 ? "day" : "days"}</p>
          </div>

          {/* Mastery chart, or a message if there is no data yet */}
          <div className="rounded-2xl border border-indigo-500/30 bg-white/5 p-6 shadow-[0_0_60px_rgba(99,102,241,0.3)]">
            <p className="mb-4 text-sm text-slate-400">Mastery per topic (%)</p>
            {chart.length === 0 ? (
              <p className="text-slate-300">Answer some quiz questions to see your progress here.</p>
            ) : (
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chart}>
                    <XAxis dataKey="topic" stroke="#94a3b8" />
                    <YAxis domain={[0, 100]} stroke="#94a3b8" />
                    <Tooltip
                      contentStyle={{ background: "#1e1b4b", border: "1px solid #6366f1", borderRadius: 8 }}
                      cursor={{ fill: "rgba(99,102,241,0.15)" }}
                    />
                    <Bar dataKey="percent" fill="#818cf8" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}