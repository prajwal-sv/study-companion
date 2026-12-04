"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, setToken } from "@/shared/api/client";

// Login and register in one card; the button text changes with the mode
export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState("");

  // Register first if needed, then log in and save the token
  async function submit() {
    setError("");
    try {
      const body = JSON.stringify({ email, password });
      if (isRegister) await api("/api/auth/register", { method: "POST", body });
      const data = await api("/api/auth/login", { method: "POST", body });
      setToken(data.access_token);
      router.push("/");
    } catch (e) {
      setError((e as Error).message);
    }
  }

  const input =
    "w-full rounded-lg border border-white/10 bg-white/5 px-4 py-3 outline-none transition focus:border-indigo-400 focus:shadow-[0_0_20px_rgba(99,102,241,0.5)]";

  return (
    <main className="flex min-h-screen items-center justify-center">
      <div className="fade-up w-96 space-y-4 rounded-2xl border border-indigo-500/30 bg-white/5 p-8 shadow-[0_0_60px_rgba(99,102,241,0.35)]">
        <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
          {isRegister ? "Create account" : "Welcome back"}
        </h1>
        <input className={input} placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input className={input} placeholder="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        {error && <p className="text-sm text-red-400">{error}</p>}
        <button
          onClick={submit}
          className="w-full rounded-lg bg-gradient-to-r from-indigo-500 to-fuchsia-500 py-3 font-semibold transition hover:scale-105 hover:shadow-[0_0_30px_rgba(217,70,239,0.6)]"
        >
          {isRegister ? "Sign up" : "Sign in"}
        </button>
        <button onClick={() => setIsRegister(!isRegister)} className="w-full text-sm text-slate-400 hover:text-white">
          {isRegister ? "Already have an account? Sign in" : "New here? Create an account"}
        </button>
      </div>
    </main>
  );
}