"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, useSyncExternalStore } from "react";
import { api, clearToken, getToken } from "@/shared/api/client";

type Feature = { name: string; title: string; icon: string };

function subscribeToAuth() {
  return () => {};
}

function getAuthSnapshot() {
  return Boolean(getToken());
}

function getAuthServerSnapshot() {
  return null;
}

const iconPaths: Record<string, string> = {
  home: "M3 10.5 12 3l9 7.5M5.5 9v11h13V9M9 20v-6h6v6",
  dashboard: "M3 3h8v8H3zM13 3h8v5h-8zM13 10h8v11h-8zM3 13h8v8H3z",
  library: "M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 1 4 17.5zM4 16h16M8 7h8M8 10h6",
  chat: "M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z",
  quiz: "M8 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V8zM8 3v5h8V3M8 14l2.5 2.5L16 11",
  planner: "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM8 14h3M8 17h7",
  account: "M20 21a8 8 0 0 0-16 0M12 13a5 5 0 1 0 0-10 5 5 0 0 0 0 10z",
  logout: "M10 17l5-5-5-5M15 12H3M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6",
  menu: "M4 6h16M4 12h16M4 18h16",
  close: "m6 6 12 12M18 6 6 18",
};

function Icon({ name, className = "nav-icon" }: { name: string; className?: string }) {
  const path = iconPaths[name] ?? iconPaths.library;

  return (
    <svg
      aria-hidden="true"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth="1.6"
      viewBox="0 0 24 24"
    >
      <path d={path} />
    </svg>
  );
}

function BrandMark() {
  return (
    <span className="brand-mark" aria-hidden="true">
      <Icon name="library" className="nav-icon" />
    </span>
  );
}

export default function ShellLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);
  const ready = useSyncExternalStore(subscribeToAuth, getAuthSnapshot, getAuthServerSnapshot);

  useEffect(() => {
    if (ready === false) router.replace("/login");
  }, [ready, router]);

  const { data: features, isLoading } = useQuery<Feature[]>({
    queryKey: ["features"],
    queryFn: () => api("/api/features"),
    enabled: ready === true,
  });

  if (ready !== true) return null;

  const activeFeature = features?.find((feature) => pathname === `/${feature.name}`);
  const pageTitle = pathname === "/" ? "Overview" : activeFeature?.title ?? "Study space";

  function logout() {
    clearToken();
    router.push("/login");
  }

  return (
    <div className="app-shell">
      {menuOpen && (
        <button
          aria-label="Close navigation menu"
          className="sidebar-backdrop"
          onClick={() => setMenuOpen(false)}
        />
      )}

      <aside className={`app-sidebar${menuOpen ? " sidebar-open" : ""}`}>
        <Link className="brand-lockup" href="/" onClick={() => setMenuOpen(false)}>
          <BrandMark />
          <span>
            <span className="brand-title">Study Companion</span>
            <span className="brand-caption">Your learning space</span>
          </span>
        </Link>

        <p className="nav-label">Workspace</p>
        <nav aria-label="Main navigation" className="side-nav">
          <Link
            aria-current={pathname === "/" ? "page" : undefined}
            className={`nav-link${pathname === "/" ? " nav-link-active" : ""}`}
            href="/"
            onClick={() => setMenuOpen(false)}
          >
            <Icon name="home" />
            <span>Overview</span>
          </Link>

          {isLoading &&
            [1, 2, 3].map((item) => (
              <div aria-hidden="true" className="loading-line" key={item} />
            ))}

          {features?.map((feature) => {
            const active = pathname === `/${feature.name}`;
            return (
              <Link
                aria-current={active ? "page" : undefined}
                className={`nav-link${active ? " nav-link-active" : ""}`}
                href={`/${feature.name}`}
                key={feature.name}
                onClick={() => setMenuOpen(false)}
              >
                <Icon name={feature.icon || feature.name} />
                <span>{feature.title}</span>
              </Link>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <p className="sidebar-note-title">Small steps add up.</p>
            <p className="sidebar-note-copy">Keep your notes close and your next study session even closer.</p>
          </div>
          <button className="logout-button" onClick={logout}>
            <Icon name="logout" />
            <span>Log out</span>
          </button>
        </div>
      </aside>

      <div className="workspace-main">
        <div className="mobile-header">
          <Link className="mobile-brand" href="/">
            <BrandMark />
            <span>Study Companion</span>
          </Link>
          <button
            aria-expanded={menuOpen}
            aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
            className="mobile-menu-button"
            onClick={() => setMenuOpen((open) => !open)}
          >
            <Icon name={menuOpen ? "close" : "menu"} />
          </button>
        </div>

        <header className="workspace-header">
          <p aria-label={`Current page: ${pageTitle}`} className="workspace-breadcrumb">
            Workspace <span aria-hidden="true">/</span> <strong>{pageTitle}</strong>
          </p>
          <div className="header-status">
            <span aria-hidden="true" className="status-dot" />
            <span>Your learning space</span>
          </div>
        </header>

        <main className="workspace-content">{children}</main>
      </div>
    </div>
  );
}
