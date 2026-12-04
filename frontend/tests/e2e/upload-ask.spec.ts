import path from "path";
import { expect, test } from "@playwright/test";

// The whole main flow: sign up, upload a PDF, wait until ready, ask a question, see sources
test("upload a PDF, then ask a question", async ({ page }) => {
  // 1. Create a fresh account (a new email each run)
  await page.goto("/login");
  await page.getByText("New here?").click();
  await page.getByPlaceholder("Email").fill(`test${Date.now()}@example.com`);
  await page.getByPlaceholder("Password").fill("test-password-123");
  await page.getByRole("button", { name: "Sign up" }).click();

  // 2. Upload the sample PDF on the Library page
  await page.getByRole("link", { name: "Library" }).click();
  const pdf = path.join(__dirname, "../../../evals/docs/Random_Forest_Lesson.pdf");
  await page.locator('input[type="file"]').setInputFiles(pdf);

  // 3. Wait until the status badge says "ready"
  await expect(page.getByText("ready", { exact: true })).toBeVisible({ timeout: 90000 });

  // 4. Ask a question on the Chat page
  await page.getByRole("link", { name: "Chat" }).click();
  await page.getByPlaceholder("Ask a question...").fill("What is a random forest?");
  await page.getByRole("button", { name: "Ask" }).click();

  // 5. A source card with a page number should appear
  await expect(page.getByText(/^Page \d+/).first()).toBeVisible({ timeout: 60000 });
});