"use client";

import { useState } from "react";
import { api } from "@/shared/api/client";

// Account page: download my data (delete comes in the next step)
export default function AccountPage() {
  const [message, setMessage] = useState("");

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

      {message && <p className="text-slate-300">{message}</p>}
    </div>
  );
}