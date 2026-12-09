// The API address; deployments set NEXT_PUBLIC_API_URL, local work uses the default
export const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

// Token helpers: the login token is kept in the browser's localStorage
export function getToken() {
  return localStorage.getItem("token");
}
export function setToken(token: string) {
  localStorage.setItem("token", token);
}
export function clearToken() {
  localStorage.removeItem("token");
}

// One function for every API call: adds the token and turns errors into messages
export async function api(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers: Record<string, string> = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (typeof options.body === "string") headers["Content-Type"] = "application/json";

  const res = await fetch(BASE + path, { ...options, headers });

  // Token expired: forget it and go back to the login page
  if (res.status === 401 && token) {
    clearToken();
    window.location.href = "/login";
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Something went wrong");
  }
  return res.json();
}