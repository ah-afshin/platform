import { randomBytes } from "node:crypto";
import { test, expect, type Browser, type Page } from "@playwright/test";

test.use({ trace: "off", screenshot: "off", video: "off" });
test.setTimeout(180_000);

type Inbox = { messages: { ID: string; To: { Address: string }[] }[] };
const origin = "http://localhost:3033";
const api = "http://localhost:8033";
const inbox = "http://127.0.0.1:8125";
const httpCodes: { path: string; status: number }[] = [];

async function captured(email: string, excluded = new Set<string>()) {
  for (let attempt = 0; attempt < 30; attempt++) {
    const list: Inbox = await (await fetch(inbox + "/api/v1/messages")).json();
    const item = list.messages.find(
      (message) =>
        !excluded.has(message.ID) &&
        message.To.some((to) => to.Address === email),
    );
    if (item)
      return (await (
        await fetch(inbox + "/api/v1/message/" + item.ID)
      ).json()) as { HTML: string; Text: string };
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  throw new Error("Synthetic capture missing");
}

function actionLink(html: string) {
  const result = [...html.matchAll(/href="([^"]+)"/g)]
    .map((match) => match[1].replaceAll("&amp;", "&"))
    .find((url) =>
      url.startsWith(
        "http://identity.localhost:8080/realms/platform/login-actions/action-token?",
      ),
    );
  if (!result) throw new Error("Captured action link missing");
  return result;
}

async function setPassword(page: Page, password: string) {
  for (const field of await page.locator("input[type=password]").all())
    await field.fill(password);
  await page.locator("input[type=submit],button[type=submit]").click();
}

async function register(browser: Browser) {
  const page = await browser.newPage();
  let callbackUrl = "";
  page.on("response", (response) => {
    const url = new URL(response.url());
    if (
      url.origin === origin &&
      [
        "/auth/login/",
        "/auth/callback/",
        "/api/v1/me/",
        "/api/v1/teaching/",
      ].includes(url.pathname)
    ) {
      httpCodes.push({ path: url.pathname, status: response.status() });
    }
    if (response.url().startsWith(origin + "/auth/callback/?"))
      callbackUrl = response.url();
  });
  const email = `identity-${randomBytes(10).toString("hex")}@example.test`;
  const password = randomBytes(24).toString("base64url") + "aA1!";
  await page.goto(origin + "/account");
  await page
    .getByRole("link", { name: "ورود، ثبت‌نام یا بازیابی دسترسی" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("lang", /^fa/);
  await page.locator("#kc-registration a").click();
  for (const [name, value] of Object.entries({
    email,
    firstName: "Synthetic",
    lastName: "Learner",
    password,
    "password-confirm": password,
  })) {
    const field = page.locator(`input[name="${name}"]`);
    if (await field.count()) await field.fill(value);
  }
  await page.locator("input[type=submit],button[type=submit]").click();
  await page.goto(actionLink((await captured(email)).HTML));
  if (await page.locator("input[type=password]").count())
    await setPassword(page, password);
  await page.waitForURL(origin + "/account");
  const profile = (await (
    await page.request.get(origin + "/api/v1/me/")
  ).json()) as { id: string; email: string };
  expect(profile.email).toBe(email);
  if (!callbackUrl) throw new Error("Callback missing");
  expect((await page.request.get(callbackUrl)).status()).toBe(401);
  return { page, email, password, id: profile.id };
}

test("real verified identity, recovery, invitations, scoped teaching and revocation", async ({
  browser,
}) => {
  let stage = "configuration";
  try {
    const password = process.env.IDENTITY_TEST_STAFF_PASSWORD;
    const offeringA = process.env.IDENTITY_TEST_OFFERING_A;
    const offeringB = process.env.IDENTITY_TEST_OFFERING_B;
    if (!password || !offeringA || !offeringB)
      throw new Error("Acceptance fixture required");
    stage = "real registration";
    const learner = await register(browser);
    const page = learner.page;
    for (const width of [360, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      await expect(
        page.getByRole("heading", { name: "اطلاعات حساب" }),
      ).toBeVisible();
      expect(await page.locator("html").getAttribute("dir")).toBe("rtl");
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
      ).toBe(true);
      await page.keyboard.press("Tab");
    }
    expect((await page.request.get(api + "/admin/")).status()).toBe(200); // Redirect follows to staff login.
    expect(
      new URL((await page.request.get(api + "/admin/")).url()).pathname,
    ).toBe("/admin/login/");
    stage = "local logout and stable repeat login";
    await page.getByRole("button", { name: "خروج از حساب" }).click();
    expect((await page.request.get(origin + "/api/v1/me/")).status()).toBe(401);
    // Returning to the same URL is not proof that the SSO round trip or the
    // page's session-renewing requests have finished. Drain the final request
    // before deliberately expiring the cookie so no old response restores it.
    const repeatReady = page.waitForResponse(
      (response) =>
        response.url() === origin + "/api/v1/teaching/" &&
        response.status() === 200,
    );
    await page
      .getByRole("link", { name: "ورود، ثبت‌نام یا بازیابی دسترسی" })
      .click();
    await page.waitForURL(origin + "/account");
    await (await repeatReady).finished();
    expect(
      (await (await page.request.get(origin + "/api/v1/me/")).json()).id,
    ).toBe(learner.id);
    stage = "browser cookie expiry";
    const cookie = (await page.context().cookies(origin)).find(
      (item) => item.name === "public_sessionid",
    );
    if (!cookie) throw new Error("Public session cookie absent");
    expect(cookie.httpOnly).toBe(true);
    expect(cookie.sameSite).toBe("Lax");
    await page
      .context()
      .addCookies([{ ...cookie, expires: Math.floor(Date.now() / 1000) - 1 }]);
    expect((await page.request.get(origin + "/api/v1/me/")).status()).toBe(401);
    stage = "SSO after browser cookie expiry";
    await page.goto(origin + "/account");
    stage = "expired-cookie sign-in link";
    const expiredReady = page.waitForResponse(
      (response) =>
        response.url() === origin + "/api/v1/teaching/" &&
        response.status() === 200,
    );
    await page
      .getByRole("link", { name: "ورود، ثبت‌نام یا بازیابی دسترسی" })
      .click();
    stage = "expired-cookie callback return";
    await page.waitForURL(origin + "/account");
    await (await expiredReady).finished();
    stage = "expired-cookie profile UUID";
    expect(
      (await (await page.request.get(origin + "/api/v1/me/")).json()).id,
    ).toBe(learner.id);
    stage = "real recovery request";
    const old: Inbox = await (await fetch(inbox + "/api/v1/messages")).json();
    const recovery = await browser.newPage();
    await recovery.goto(origin + "/account");
    await recovery
      .getByRole("link", { name: "ورود، ثبت‌نام یا بازیابی دسترسی" })
      .click();
    await recovery
      .locator('a[href*="/login-actions/reset-credentials"]')
      .click();
    await recovery.locator("input[name=username]").fill(learner.email);
    await recovery.locator("input[type=submit],button[type=submit]").click();
    stage = "real recovery capture and reset";
    await recovery.goto(
      actionLink(
        (
          await captured(
            learner.email,
            new Set(old.messages.map((item) => item.ID)),
          )
        ).HTML,
      ),
    );
    await setPassword(recovery, learner.password + "2");
    stage = "real recovery callback";
    await recovery.waitForURL(origin + "/account");
    expect(
      (await (await recovery.request.get(origin + "/api/v1/me/")).json()).id,
    ).toBe(learner.id);
    stage = "limited staff login";
    const staff = await browser.newPage();
    await staff.goto(api + "/admin/login/");
    await staff.locator("#id_username").fill("identity-acceptance-staff");
    await staff.locator("#id_password").fill(password);
    await staff.locator("input[type=submit]").click();
    await staff.waitForURL(api + "/admin/");
    expect((await staff.request.get(origin + "/api/v1/me/")).status()).toBe(
      401,
    );
    stage = "staff invitation and captured explicit acceptance";
    const beforeInvite: Inbox = await (
      await fetch(inbox + "/api/v1/messages")
    ).json();
    await staff.goto(api + "/admin/accounts/invitation/add/");
    await staff.locator("#id_email").fill(learner.email);
    await staff.locator('input[name="_save"]').click();
    await staff.waitForURL(api + "/admin/accounts/invitation/");
    const inviteText = (
      await captured(
        learner.email,
        new Set(beforeInvite.messages.map((item) => item.ID)),
      )
    ).Text;
    const invite = inviteText.match(
      /http:\/\/localhost:3033\/account#invite=[A-Za-z0-9_-]+/,
    )?.[0];
    if (!invite) throw new Error("Invitation capture missing");
    await recovery.goto(invite);
    await recovery.getByRole("button", { name: "پذیرش دعوت تدریس" }).click();
    await expect(recovery.getByRole("status")).toContainText("دعوت پذیرفته شد");
    stage = "staff assignment and scoped list/detail";
    await staff.goto(api + "/admin/catalog/teachingassignment/add/");
    await staff.locator("#id_account").selectOption(learner.id);
    await staff.locator("#id_offering").selectOption(offeringA);
    await staff.locator("#id_is_active").check();
    await staff.locator('input[name="_save"]').click();
    await staff.waitForURL(api + "/admin/catalog/teachingassignment/");
    const assignmentPath = await staff
      .locator("#result_list tbody th a")
      .first()
      .getAttribute("href");
    if (!assignmentPath) throw new Error("Assignment path missing");
    await recovery.goto(origin + "/account");
    await recovery.locator(`a[href="/teaching/${offeringA}"]`).click();
    await expect(
      recovery.getByRole("heading", { name: "نوبت تدریس", exact: true }),
    ).toBeVisible();
    for (const width of [360, 1280]) {
      await recovery.setViewportSize({ width, height: 900 });
      expect(
        await recovery.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
      await recovery.keyboard.press("Tab");
      await expect(recovery.locator(":focus")).toBeVisible();
    }
    expect(
      (await recovery.request.get(origin + "/api/v1/teaching/")).status(),
    ).toBe(200);
    expect(
      (
        await (await recovery.request.get(origin + "/api/v1/teaching/")).json()
      ).results.map((item: { id: string }) => item.id),
    ).toEqual([offeringA]);
    expect(
      (
        await recovery.request.get(origin + `/api/v1/teaching/${offeringA}/`)
      ).status(),
    ).toBe(200);
    expect(
      (
        await recovery.request.get(origin + `/api/v1/teaching/${offeringB}/`)
      ).status(),
    ).toBe(404);
    stage = "second real identity isolation";
    const other = await register(browser);
    const beforeOtherInvite: Inbox = await (
      await fetch(inbox + "/api/v1/messages")
    ).json();
    await staff.goto(api + "/admin/accounts/invitation/add/");
    await staff.locator("#id_email").fill(other.email);
    await staff.locator('input[name="_save"]').click();
    await staff.waitForURL(api + "/admin/accounts/invitation/");
    const otherText = (
      await captured(
        other.email,
        new Set(beforeOtherInvite.messages.map((item) => item.ID)),
      )
    ).Text;
    const otherLink = otherText.match(
      /http:\/\/localhost:3033\/account#invite=[A-Za-z0-9_-]+/,
    )?.[0];
    if (!otherLink) throw new Error("Second invitation missing");
    await other.page.goto(otherLink);
    await other.page.getByRole("button", { name: "پذیرش دعوت تدریس" }).click();
    await expect(other.page.getByRole("status")).toContainText(
      "دعوت پذیرفته شد",
    );
    await staff.goto(api + "/admin/catalog/teachingassignment/add/");
    await staff.locator("#id_account").selectOption(other.id);
    await staff.locator("#id_offering").selectOption(offeringB);
    await staff.locator("#id_is_active").check();
    await staff.locator('input[name="_save"]').click();
    await staff.waitForURL(api + "/admin/catalog/teachingassignment/");
    expect(
      (
        await other.page.request.get(origin + `/api/v1/teaching/${offeringB}/`)
      ).status(),
    ).toBe(200);
    expect(
      (
        await other.page.request.get(origin + `/api/v1/teaching/${offeringA}/`)
      ).status(),
    ).toBe(404);
    stage = "staff revocation on existing public session";
    await staff.goto(api + assignmentPath);
    await staff.locator("#id_is_active").uncheck();
    await staff.locator('input[name="_save"]').click();
    await staff.waitForURL(api + "/admin/catalog/teachingassignment/");
    expect(
      (
        await recovery.request.get(origin + `/api/v1/teaching/${offeringA}/`)
      ).status(),
    ).toBe(404);
    expect(
      (await (await recovery.request.get(origin + "/api/v1/teaching/")).json())
        .results,
    ).toEqual([]);
    expect((await recovery.request.get(origin + "/api/v1/me/")).status()).toBe(
      200,
    );
    stage = "staff suspension";
    await staff.goto(api + `/admin/accounts/account/${learner.id}/change/`);
    await staff.locator("#id_is_active").uncheck();
    await staff.locator('input[name="_save"]').click();
    expect((await recovery.request.get(origin + "/api/v1/me/")).status()).toBe(
      401,
    );
  } catch {
    // Never let browser call logs expose action links, callback codes or inbox bodies.
    throw new Error(
      `Identity acceptance failed at: ${stage}; HTTP status-only diagnostics=${JSON.stringify(httpCodes.slice(-12))}; sensitive details suppressed`,
    );
  }
});
