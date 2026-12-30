import { afterEach, expect, test, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import type { Offering } from "@platform/api-client";
import { getOfferings } from "@platform/api-client";
import {
  AuthoredText,
  CatalogEmpty,
  CatalogUnavailable,
  OfferingSchedule,
} from "../components/catalog";
import Loading from "../app/courses/loading";
import { rialPrice, tehranDate } from "../lib/format";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("formats whole IRR without Number precision loss", () => {
  expect(rialPrice("9007199254740993")).toBe("۹٬۰۰۷٬۱۹۹٬۲۵۴٬۷۴۰٬۹۹۳ ریال");
});

test("uses the Persian calendar and Tehran date across midnight", () => {
  expect(tehranDate("2025-03-20T20:00:00Z")).toContain("اسفند");
  expect(tehranDate("2025-03-20T21:00:00Z")).toContain("۱ فروردین ۱۴۰۴");
  expect(tehranDate("2025-03-20T21:00:00Z")).toContain("۰۰:۳۰");
  expect(tehranDate("2025-03-20T21:00:00Z")).toContain("به وقت تهران");
});

test("isolates technical text without interpreting HTML", () => {
  const { container } = render(
    <p>
      <AuthoredText text="Embedded Linux روی ARM با /dev/ttyUSB0 <script>" />
    </p>,
  );
  expect(container.querySelectorAll('bdi[dir="ltr"]')).toHaveLength(3);
  expect(container.querySelector("script")).toBeNull();
});

test("empty, unavailable with retry, and loading have distinct semantics", () => {
  const view = render(<CatalogEmpty />);
  expect(screen.getByRole("status").textContent).toContain("هنوز نوبتی");
  view.rerender(<CatalogUnavailable retry="/courses" />);
  expect(screen.getByRole("alert").textContent).toContain(
    "دریافت دوره‌ها ممکن نیست",
  );
  expect(
    screen
      .getByRole("button", { name: "تلاش دوباره" })
      .closest("form")
      ?.getAttribute("action"),
  ).toBe("/courses");
  view.rerender(<Loading />);
  expect(screen.getByRole("status").textContent).toContain("در حال دریافت");
});

test("schedule exposes exact price and machine-readable instants", () => {
  const offering: Offering = {
    id: "sample",
    course_slug: "linux",
    course_title: "Linux",
    course_summary: "Summary",
    instructor_label: "مدرس نمونه",
    starts_at: "2025-03-20T21:00:00Z",
    ends_at: "2025-04-01T21:00:00Z",
    enrollment_deadline: "2025-03-01T21:00:00Z",
    price_irr: "12500000",
    currency: "IRR",
  };
  const { container } = render(<OfferingSchedule offering={offering} />);
  expect(screen.getByText("۱۲٬۵۰۰٬۰۰۰ ریال")).toBeTruthy();
  expect(container.querySelector("time")?.dateTime).toBe(offering.starts_at);
});

test("client distinguishes provider failure, missing resource and empty data", async () => {
  const fetcher = vi.fn().mockResolvedValue(new Response("", { status: 503 }));
  vi.stubGlobal("fetch", fetcher);
  expect((await getOfferings("http://api")).state).toBe("unavailable");
  fetcher.mockResolvedValue(new Response("", { status: 404 }));
  expect((await getOfferings("http://api")).state).toBe("missing");
  fetcher.mockResolvedValue(
    new Response(
      JSON.stringify({ count: 0, next: null, previous: null, results: [] }),
    ),
  );
  const result = await getOfferings("http://api");
  expect(result.state).toBe("ok");
  expect(fetcher.mock.calls[0][1].cache).toBe("no-store");
});
