"use client";

// Shown when a feature page crashes; "Try again" re-renders just that page
export default function FeatureError({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div className="mx-auto max-w-md rounded-2xl border border-red-500/40 bg-red-500/10 p-8 text-center shadow-[0_0_40px_rgba(239,68,68,0.3)]">
      <h2 className="text-xl font-bold text-red-300">Something went wrong</h2>
      <p className="mt-2 text-sm text-slate-300">{error.message}</p>
      <button
        onClick={reset}
        className="mt-5 rounded-lg bg-red-500/30 px-5 py-2 transition hover:scale-105 hover:bg-red-500/50"
      >
        Try again
      </button>
    </div>
  );
}