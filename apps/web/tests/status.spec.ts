import { expect, test } from "@playwright/test";

test("renders the Persian status returned by the real API", async ({
  page,
}) => {
  const expected =
    process.env.PLAYWRIGHT_EXPECT === "database" ? "database" : "ready";
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "fa");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(
    page.getByRole("heading", { name: "وضعیت سامانه" }),
  ).toBeVisible();
  await expect(page.getByRole("status")).toHaveAttribute(
    "data-state",
    expected,
  );
  await expect(page.getByRole("status")).toHaveText(
    expected === "database"
      ? "پایگاه داده موقتاً در دسترس نیست"
      : "سامانه آماده است",
  );
  expect(
    await page.locator("body").evaluate((body) => body.scrollWidth),
  ).toBeLessThanOrEqual(360);
});
