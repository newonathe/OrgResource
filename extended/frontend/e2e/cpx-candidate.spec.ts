import { test, expect } from "@playwright/test";

const username = process.env.CPX_E2E_USERNAME;
const password = process.env.CPX_E2E_PASSWORD;
const orgId = process.env.CPX_E2E_ORG;
const resourceId = process.env.CPX_E2E_RESOURCE;
const output = process.env.CPX_E2E_QR_OUT;

test.skip(!username || !password || !orgId || !resourceId || !output, "Requires the owned CPX window fixture");

test("deep link waits for authentication and explicit organization selection", async ({ page }) => {
  test.setTimeout(90_000);
  const path = "/#/resource/" + orgId + "/" + resourceId;
  const reads: string[] = [];
  page.on("request", request => {
    if (request.url().includes("/catalog/" + resourceId)) reads.push(request.url());
  });
  await page.setViewportSize({ width: 360, height: 840 });
  await page.goto(path);
  await expect(page.getByRole("heading", { name: "Welcome back" })).toBeVisible({ timeout: 45_000 });
  expect(reads).toHaveLength(0);
  await page.getByLabel("Username").fill(username!);
  await page.getByLabel("Password", { exact: true }).fill(password!);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: /Choose an organization/ })).toBeVisible({ timeout: 35_000 });
  expect(reads).toHaveLength(0);
  await page.getByRole("button", { name: "Open workspace" }).click();
  await expect(page.getByRole("heading", { name: "Fixture tripods" })).toBeVisible({ timeout: 30_000 });
  expect(reads.length).toBeGreaterThan(0);
  await expect(page.getByRole("img", { name: "Image of Fixture tripods" })).toBeVisible();
  const qr = page.getByRole("img", { name: "QR code for the resource link shown below" });
  await expect(qr).toBeVisible();
  await qr.screenshot({ path: output });
  await expect(page.getByLabel("Resource URL")).toHaveValue(new URL(path, page.url()).href);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
  await page.getByRole("link", { name: "Back to catalog" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Resource catalog", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Fixture tripods" })).toBeVisible();
  await page.goto("/#/inbox");
  await expect(page.getByRole("list", { name: "Inbox summaries" })).toBeVisible();
});
