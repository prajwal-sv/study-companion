"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, clearToken } from "@/shared/api/client";

export default function AccountPage() {
  const [message, setMessage] = useState("");
  const router = useRouter();
  const [confirmText, setConfirmText] = useState("");

  // Ask the backend for all my data and save it as a JSON file
  async function exportData() {
    try {
      const data = await api("/api/account/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = "my-study-data.json";
      link.click();
      setMessage("Your data was downloaded.");
    } catch (e) {
      setMessage((e as Error).message);
    }
  }

  function logout() {
    clearToken();
    router.replace("/login");
  }

  async function deleteAccount() {
    try {
      await api("/api/account/me?confirm=DELETE", { method: "DELETE" });
      clearToken();
      router.replace("/login");
    } catch (e) {
      setMessage((e as Error).message);
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
        Account
      </h1>

      {/* Export card */}
      <div className="rounded-2xl border border-indigo-500/30 bg-white/5 p-6 shadow-[0_0_60px_rgba(99,102,241,0.3)]">
        <p className="mb-4 text-slate-300">Download everything the app stores about you.</p>
        <button
          onClick={exportData}
          className="rounded-lg bg-indigo-500 px-5 py-2 font-medium transition hover:bg-indigo-400 hover:shadow-[0_0_20px_rgba(99,102,241,0.6)]"
        >
          Export my data
        </button>
      </div>
      
            {/* Delete card: the button works only after typing DELETE */}
      <div className="rounded-2xl border border-red-500/30 bg-white/5 p-6 shadow-[0_0_60px_rgba(239,68,68,0.25)]">
        <p className="mb-4 text-slate-300">
          Permanently delete your account, notes, quizzes and plans. This cannot be undone.
          Type DELETE to confirm.
        </p>
        <input
          value={confirmText}
          onChange={(e) => setConfirmText(e.target.value)}
          className="mr-3 rounded-lg border border-white/10 bg-white/5 px-3 py-2"
          placeholder="DELETE"
        />
        <button
          onClick={deleteAccount}
          disabled={confirmText !== "DELETE"}
          className="rounded-lg bg-red-500 px-5 py-2 font-medium transition hover:bg-red-400 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Delete everything
        </button>
      </div>

      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="mb-2 text-lg font-semibold">Sign out</h2>
        <p className="mb-4 text-slate-300">Sign out of Study Companion on this device.</p>
        <button
          onClick={logout}
          className="rounded-lg border border-white/15 px-5 py-2 font-medium transition hover:border-indigo-400/50 hover:bg-white/10"
          type="button"
        >
          Log out
        </button>
      </div>

      {message && <p className="text-slate-300">{message}</p>}
    </div>
  );
}