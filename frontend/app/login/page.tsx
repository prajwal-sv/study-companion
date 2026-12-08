"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api, setToken } from "@/shared/api/client";

function BrandMark() {
  return (
    <span aria-hidden="true" className="brand-mark">
      <svg
        className="nav-icon"
        fill="none"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.6"
        viewBox="0 0 24 24"
      >
        <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 1 4 17.5zM4 16h16M8 7h8" />
      </svg>
    </span>
  );
}

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isRegister, setIsRegister] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isSubmitting) return;

    setError("");
    setIsSubmitting(true);
    try {
      const body = JSON.stringify({ email, password });
      if (isRegister) await api("/api/auth/register", { method: "POST", body });
      const data = await api("/api/auth/login", { method: "POST", body });
      setToken(data.access_token);
      router.push("/");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setIsSubmitting(false);
    }
  }

  function toggleMode() {
    setError("");
    setIsRegister((registering) => !registering);
  }

  return (
    <main className="auth-page">
      <section aria-label="About Study Companion" className="auth-story">
        <Link className="auth-brand" href="/login">
          <BrandMark />
          <span>
            <span className="brand-title">Study Companion</span>
            <span className="brand-caption">Your learning space</span>
          </span>
        </Link>

        <div className="auth-story-content">
          <div className="eyebrow"><span aria-hidden="true" className="status-dot" /> A better way to study</div>
          <h1 className="auth-title">Make your<br />notes <span>work for you.</span></h1>
          <p className="auth-description">
            Bring your study material together, ask better questions, and turn what you learn into lasting progress.
          </p>
        </div>

        <div className="auth-story-footer">YOUR NOTES · YOUR PACE · YOUR PROGRESS</div>
      </section>

      <section aria-labelledby="auth-heading" className="auth-form-side">
        <div className="auth-card">
          <div className="auth-card-eyebrow">{isRegister ? "Start your study space" : "Welcome back"}</div>
          <h2 id="auth-heading">{isRegister ? "Create your account" : "Sign in to continue"}</h2>
          <p className="auth-card-description">
            {isRegister ? "A focused place for everything you are learning." : "Your notes and next steps are right where you left them."}
          </p>

          <form className="auth-form" onSubmit={submit}>
            <label className="auth-field" htmlFor="email">
              Email address
              <input
                autoComplete="email"
                className="auth-input"
                id="email"
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                required
                type="email"
                value={email}
              />
            </label>

            <label className="auth-field" htmlFor="password">
              Password
              <input
                autoComplete={isRegister ? "new-password" : "current-password"}
                className="auth-input"
                id="password"
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter your password"
                required
                type="password"
                value={password}
              />
            </label>

            {error && <p className="auth-error" role="alert">{error}</p>}

            <button className="auth-submit" disabled={isSubmitting} type="submit">
              {isSubmitting ? "One moment..." : isRegister ? "Create account" : "Sign in"}
              {!isSubmitting && <span aria-hidden="true">→</span>}
            </button>
          </form>

          <p className="auth-switch">
            {isRegister ? "Already have an account? " : "New to Study Companion? "}
            <button onClick={toggleMode} type="button">
              {isRegister ? "Sign in" : "Create an account"}
            </button>
          </p>
        </div>
      </section>
    </main>
  );
}
