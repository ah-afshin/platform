import { expect, test } from "@playwright/test";

const phase = process.env.CATALOG_EXPECT ?? "ready";

for (const width of [360, 1280]) {
  test(`catalog ${phase} at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/courses");
    await expect(page.locator("html")).toHaveAttribute("lang", "fa");
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await expect(
      page.getByRole("link", { name: "دوره‌ها", exact: true }),
    ).toBeVisible();
    await page.getByRole("link", { name: "دوره‌ها", exact: true }).focus();
    await page.keyboard.press("Tab");
    await expect(
      page.getByRole("link", { name: "وضعیت سامانه", exact: true }),
    ).toBeFocused();
    if (phase === "empty") {
      await expect(page.getByRole("status")).toContainText("هنوز نوبتی");
    } else if (phase === "unavailable") {
      await expect(
        page.getByRole("alert", { name: "دریافت دوره‌ها ممکن نیست" }),
      ).toContainText("دریافت دوره‌ها ممکن نیست");
      await expect(
        page.getByRole("button", { name: "تلاش دوباره" }),
      ).toBeVisible();
      await expect(page.getByText("هنوز نوبتی", { exact: false })).toHaveCount(
        0,
      );
    } else {
      await expect(page.locator("article")).toHaveCount(2);
      await expect(page.getByText("۱۲٬۵۰۰٬۰۰۰ ریال")).toBeVisible();
      await expect(page.getByText("۱۸٬۰۰۰٬۰۰۰ ریال")).toBeVisible();
      await page
        .getByRole("link", { name: "سرفصل و مقایسهٔ نوبت‌ها" })
        .first()
        .click();
      await expect(page).toHaveURL(/\/courses\/embedded-linux$/);
      await expect(page.getByRole("heading", { level: 1 })).toHaveText(
        "آموزش Embedded Linux",
      );
      await expect(page.locator("article")).toHaveCount(2);
      await expect(page.getByText("۱۲٬۵۰۰٬۰۰۰ ریال")).toBeVisible();
      await expect(page.getByText("۱۸٬۰۰۰٬۰۰۰ ریال")).toBeVisible();
      await expect(
        page.locator('bdi[dir="ltr"]').filter({ hasText: "/dev/ttyUSB0" }),
      ).toBeVisible();
      await expect(page.locator("time").first()).toContainText("به وقت تهران");
      await expect(page.locator("time").first()).toContainText("۰۰:۱۵");
      if (process.env.CATALOG_SCREENSHOT_DIR) {
        await page.screenshot({
          path: `${process.env.CATALOG_SCREENSHOT_DIR}/catalog-detail-${width}.png`,
          fullPage: true,
        });
      }
      expect(await page.locator("time").first().innerText()).toMatch(/[۰-۹]/);
      await page.getByRole("link", { name: "دوره‌ها", exact: true }).click();
      await expect(page.locator("article")).toHaveCount(2);
    }
    expect(
      await page.locator("body").evaluate((body) => body.scrollWidth),
    ).toBeLessThanOrEqual(width);
    if (phase !== "unavailable") {
      await page.goto("/courses/draft-parent");
      await expect(
        page.getByRole("heading", { name: "دوره پیدا نشد" }),
      ).toBeVisible();
      expect(await page.content()).not.toContain("پیش‌نویس خصوصی");
    }
  });
}
