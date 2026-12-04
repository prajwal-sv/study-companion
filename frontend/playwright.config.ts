import { defineConfig } from "@playwright/test";

// Tests live in tests/e2e; the app must already be running on port 3000
export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 180000,
  use: { baseURL: "http://localhost:3000" },
});