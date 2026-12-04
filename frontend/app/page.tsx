// Temporary home page: a glowing, pulsing title to check the style works
export default function Home() {
  return (
    <main className="flex min-h-screen items-center justify-center">
      <div className="rounded-2xl border border-indigo-500/30 bg-white/5 p-10 shadow-[0_0_60px_rgba(99,102,241,0.35)] transition hover:scale-105">
        <h1 className="animate-pulse bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-4xl font-bold text-transparent">
          AI Study Companion
        </h1>
      </div>
    </main>
  );
}