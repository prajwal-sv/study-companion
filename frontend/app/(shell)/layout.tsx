"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, clearToken, getToken } from "@/shared/api/client";

type Feature = { name: string; title: string; icon: string };

// Wraps all logged-in pages: auth guard, sidebar and content area
export default function ShellLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [ready, setReady] = useState(false);

  // Auth guard: no token means go to the login page
  useEffect(() => {
    if (!getToken()) router.replace("/login");
    else setReady(true);
  }, [router]);

  // Sidebar items come from the backend, so new features appear on their own
  const { data: features, isLoading } = useQuery<Feature[]>({
    queryKey: ["features"],
    queryFn: () => api("/api/features"),
    enabled: ready,
  });

  if (!ready) return null;

  return (
    <div className="flex min-h-screen">
      <aside className="w-60 space-y-2 border-r border-white/10 bg-white/5 p-5 backdrop-blur">
        <Link href="/" className="mb-6 block bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-xl font-bold text-transparent">
          Study Companion
        </Link>

        {/* Pulsing placeholders while the feature list loads */}
        {isLoading && [1, 2, 3].map((n) => <div key={n} className="h-10 animate-pulse rounded-lg bg-white/10" />)}

        {features?.map((f) => (
          <Link
            key={f.name}
            href={`/${f.name}`}
            className={`block rounded-lg px-4 py-2 transition hover:translate-x-1 hover:bg-indigo-500/20 hover:shadow-[0_0_20px_rgba(99,102,241,0.4)] ${
              pathname === `/${f.name}` ? "bg-indigo-500/30" : ""
            }`}
          >
            {f.title}
          </Link>
        ))}

        <button
          onClick={() => {
            clearToken();
            router.push("/login");
          }}
          className="mt-8 text-sm text-slate-400 hover:text-white"
        >
          Log out
        </button>
      </aside>

      <main className="fade-up flex-1 p-8">{children}</main>
    </div>
  );
}