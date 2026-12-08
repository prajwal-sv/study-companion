"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/shared/api/client";

type MasteryData = {
  topics: { topic: string; score: number }[];
  streak: number;
};

type Document = { id: number; filename: string; status: string };

const actions = [
  { href: "/library", title: "Add to your library", subtitle: "Upload notes and study material", icon: "library" },
  { href: "/chat", title: "Ask your notes", subtitle: "Find an answer with page citations", icon: "chat" },
  { href: "/quiz", title: "Practice a topic", subtitle: "Build a quiz from your notes", icon: "quiz" },
  { href: "/planner", title: "Plan your week", subtitle: "Make time for what matters", icon: "planner" },
];

const iconPaths: Record<string, string> = {
  library: "M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 1 4 17.5zM4 16h16M8 7h8",
  chat: "M21 11.5a8.5 8.5 0 0 1-12.3 7.6L3 21l1.9-5.7a8.5 8.5 0 1 1 16.1-3.8zM8 10h8M8 14h5",
  quiz: "M8 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V8zM8 3v5h8V3M8 14l2.5 2.5L16 11",
  planner: "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM8 14h3M8 17h7",
};

function ActionIcon({ name }: { name: string }) {
  return (
    <svg
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth="1.6"
      viewBox="0 0 24 24"
    >
      <path d={iconPaths[name]} />
    </svg>
  );
}

function StatCard({
  label,
  value,
  note,
  icon,
  delay,
}: {
  label: string;
  value: string;
  note: string;
  icon: string;
  delay: number;
}) {
  return (
    <article className="stat-panel fade-up" style={{ animationDelay: `${delay}ms` }}>
      <span className="stat-icon"><ActionIcon name={icon} /></span>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      <div className="stat-footnote">{note}</div>
    </article>
  );
}

export default function Home() {
  const { data: mastery, isLoading: masteryLoading, isError: masteryError } = useQuery<MasteryData>({
    queryKey: ["mastery"],
    queryFn: () => api("/api/dashboard/mastery"),
  });
  const { data: documents, isLoading: documentsLoading, isError: documentsError } = useQuery<Document[]>({
    queryKey: ["documents"],
    queryFn: () => api("/api/library/documents"),
  });

  const topics = mastery?.topics ?? [];
  const average = topics.length
    ? Math.round((topics.reduce((total, topic) => total + topic.score, 0) / topics.length) * 100)
    : 0;
  const strongestTopics = topics
    .slice()
    .sort((first, second) => second.score - first.score)
    .slice(0, 4);

  return (
    <div>
      <section aria-labelledby="welcome-title" className="dashboard-hero fade-up">
        <div className="hero-copy">
          <div className="eyebrow"><span aria-hidden="true" className="status-dot" /> Your study space</div>
          <h1 className="dashboard-title" id="welcome-title">
            Learn at your<br /><span>own rhythm.</span>
          </h1>
          <p className="dashboard-description">
            Your notes, AI study partner, and next steps — all in one calm place to make progress.
          </p>
        </div>
        <div aria-hidden="true" className="hero-orbit">
          <ActionIcon name="library" />
        </div>
      </section>

      <section aria-labelledby="snapshot-heading">
        <div className="section-heading">
          <div>
            <h2 id="snapshot-heading">Your progress</h2>
            <p>A little progress, consistently, goes a long way.</p>
          </div>
          <Link className="text-link" href="/dashboard">View dashboard <span aria-hidden="true">→</span></Link>
        </div>

        <div className="stats-grid">
          <StatCard
            delay={60}
            icon="planner"
            label="Study streak"
            note={masteryError ? "Progress unavailable" : "Keep your momentum going"}
            value={masteryLoading ? "—" : `${mastery?.streak ?? 0} days`}
          />
          <StatCard
            delay={120}
            icon="library"
            label="Notes in your library"
            note={documentsError ? "Library unavailable" : "Ready when you are"}
            value={documentsLoading ? "—" : String(documents?.length ?? 0)}
          />
          <StatCard
            delay={180}
            icon="quiz"
            label="Topics practiced"
            note={masteryError ? "Progress unavailable" : "Topics with quiz activity"}
            value={masteryLoading ? "—" : String(topics.length)}
          />
          <StatCard
            delay={240}
            icon="chat"
            label="Average mastery"
            note={masteryError ? "Progress unavailable" : "Across your practiced topics"}
            value={masteryLoading ? "—" : `${average}%`}
          />
        </div>
      </section>

      <div className="dashboard-lower">
        <section aria-labelledby="mastery-heading" className="dashboard-panel fade-up" style={{ animationDelay: "280ms" }}>
          <div className="panel-heading">
            <h2 id="mastery-heading">Topic mastery</h2>
            <span>Top topics</span>
          </div>
          {masteryLoading ? (
            <div aria-label="Loading topic mastery" className="mastery-list">
              {[1, 2, 3].map((item) => <div className="loading-line" key={item} />)}
            </div>
          ) : masteryError ? (
            <p className="empty-state" role="alert">Your progress could not be loaded. Try refreshing in a moment.</p>
          ) : strongestTopics.length ? (
            <div className="mastery-list">
              {strongestTopics.map(({ topic, score }, index) => {
                const percent = Math.max(0, Math.min(100, Math.round(score * 100)));
                return (
                  <div className="mastery-row" key={topic}>
                    <div className="mastery-label-row">
                      <span>{topic}</span><span>{percent}%</span>
                    </div>
                    <div
                      aria-label={`${topic}: ${percent}% mastery`}
                      aria-valuemax={100}
                      aria-valuemin={0}
                      aria-valuenow={percent}
                      className="mastery-track"
                      role="progressbar"
                    >
                      <div className="mastery-fill" style={{ width: `${percent}%`, animationDelay: `${index * 100}ms` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="empty-state">
              Your topic progress will show up here after you practice. <Link href="/quiz">Start a quiz →</Link>
            </p>
          )}
        </section>

        <section aria-labelledby="actions-heading" className="dashboard-panel fade-up" style={{ animationDelay: "340ms" }}>
          <div className="panel-heading">
            <h2 id="actions-heading">Pick up where you like</h2>
            <span>Quick actions</span>
          </div>
          <div className="quick-actions">
            {actions.map((action) => (
              <Link className="quick-action" href={action.href} key={action.href}>
                <span className="quick-action-icon"><ActionIcon name={action.icon} /></span>
                <span className="quick-action-copy">
                  <span className="quick-action-title">{action.title}</span>
                  <span className="quick-action-subtitle">{action.subtitle}</span>
                </span>
                <span aria-hidden="true" className="quick-action-arrow">→</span>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
