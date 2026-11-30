import { test, expect } from "@playwright/test";
import { writeFile } from "node:fs/promises";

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
  await qr.evaluate(element => element.scrollIntoView({ block: "center", behavior: "instant" }));
  expect(await qr.evaluate(element => {
    const bounds = element.getBoundingClientRect();
    const center = bounds.left + bounds.width / 2;
    return [bounds.top + 2, bounds.bottom - 2].every(y => document.elementFromPoint(center, y) === element);
  })).toBe(true);
  await qr.screenshot({ path: output });
  // Retain the unscaled symbol in addition to the existing viewport screenshot.
  // Capture the actual image bytes, not a re-encoded URL string.
  const native = await qr.evaluate(async element => {
    if (!(element instanceof HTMLImageElement)) throw new Error("Expected QR image");
    await element.decode();
    if (!element.naturalWidth || element.naturalWidth !== element.naturalHeight)
      throw new Error("Invalid intrinsic QR dimensions");
    const canvas = document.createElement("canvas");
    canvas.width = element.naturalWidth;
    canvas.height = element.naturalHeight;
    const context = canvas.getContext("2d");
    if (!context) throw new Error("QR canvas unavailable");
    context.imageSmoothingEnabled = false;
    context.drawImage(element, 0, 0);
    return { gif: element.currentSrc, png: canvas.toDataURL("image/png"),
      width: canvas.width, height: canvas.height };
  });
  expect(native.width).toBeGreaterThan(0);
  expect(native.height).toBe(native.width);
  expect(native.gif).toMatch(/^data:image\/gif;base64,/);
  expect(native.png).toMatch(/^data:image\/png;base64,/);
  const gif = Buffer.from(native.gif.slice(native.gif.indexOf(",") + 1), "base64");
  const png = Buffer.from(native.png.slice(native.png.indexOf(",") + 1), "base64");
  expect(gif.subarray(0, 6).toString("ascii")).toMatch(/^GIF8[79]a$/);
  expect(png.subarray(0, 8).toString("hex")).toBe("89504e470d0a1a0a");
  // The fixture owns a fresh output directory; never overwrite prior evidence.
  await writeFile(output! + ".native.gif", gif, { flag: "wx" });
  await writeFile(output! + ".native.png", png, { flag: "wx" });
  const expectedUrl = new URL(path, page.url()).href;
  await expect(page.getByLabel("Resource URL")).toHaveValue(expectedUrl);
  await writeFile(output! + ".expected-url", expectedUrl, { flag: "wx" });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
  await page.getByRole("link", { name: "Back to catalog" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Resource catalog", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Fixture tripods" })).toBeVisible();
  await page.goto("/#/inbox");
  await expect(page.getByRole("list", { name: "Inbox summaries" })).toBeVisible();
});
