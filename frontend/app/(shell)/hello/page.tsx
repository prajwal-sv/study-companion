"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/shared/api/client";

// A trivial page: shows whatever the hello feature returns
export default function HelloPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["hello"],
    queryFn: () => api("/api/hello/"),
  });

  return (
    <div className="mx-auto max-w-md rounded-2xl border border-indigo-500/30 bg-white/5 p-8 shadow-[0_0_60px_rgba(99,102,241,0.35)]">
      <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
        Hello
      </h1>
      {isLoading ? (
        <div className="mt-4 h-6 animate-pulse rounded bg-white/10" />
      ) : (
        <pre className="mt-4 text-slate-300">{JSON.stringify(data)}</pre>
      )}
    </div>
  );
}