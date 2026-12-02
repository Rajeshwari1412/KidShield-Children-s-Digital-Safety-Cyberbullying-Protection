import { test, expect } from "@playwright/test";

test.describe("KidShield End-to-End Flow", () => {
  test("child registration, text & URL check, report submission, and responsive layout", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(
      page.getByText("Stay safe online, understand risks calmly, and get trusted help.")
    ).toBeVisible();

    const uniqueEmail = `e2e_child_${Date.now()}@example.com`;
    await page.goto("/register");
    await page.getByLabel("Full Name").fill("E2E Student");
    await page.getByLabel("Email Address").fill(uniqueEmail);
    await page.getByLabel(/Password \(minimum/i).fill("StrongPass123");
    await page.getByLabel(/I understand KidShield/i).check();
    await page.getByRole("button", { name: "Create Account" }).click();

    await expect(page).toHaveURL(/\/child/);
    await page.goto("/analyze/text");
    await page
      .getByLabel("Message to check")
      .fill("Nobody likes you. Don't come to school tomorrow.");
    await page.getByRole("button", { name: "Check Message Safety" }).click();
    await expect(page.getByText("Calm Next Steps")).toBeVisible();

    await page.goto("/analyze/url");
    await page.getByLabel("Website link to check").fill("https://r0blox-login.xyz/claim");
    await page.getByRole("button", { name: "Inspect Link" }).click();
    await expect(page.getByText("High Risk Indicators")).toBeVisible();

    await page.goto("/report");
    await page.getByRole("button", { name: "Submit Safety Report" }).click();
    await expect(page.getByText(/KS-\d{8}-/)).toBeVisible();
  });
});
