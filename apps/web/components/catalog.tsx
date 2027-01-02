import Link from "next/link";
import type { Offering } from "@platform/api-client";
import { rialPrice, tehranDate } from "../lib/format";

export function AuthoredText({ text }: { text: string }) {
  return text.split(/(Embedded Linux|ARM|\/dev\/ttyUSB0)/g).map((part, i) =>
    /^(Embedded Linux|ARM|\/dev\/ttyUSB0)$/.test(part) ? (
      <bdi dir="ltr" key={i}>
        {part}
      </bdi>
    ) : (
      part
    ),
  );
}

export function CatalogNav() {
  return (
    <nav aria-label="راهبری اصلی">
      <Link href="/courses" prefetch={false}>
        دوره‌ها
      </Link>
      <Link href="/" prefetch={false}>
        وضعیت سامانه
      </Link>
      <Link href="/account" prefetch={false}>
        حساب کاربری
      </Link>
    </nav>
  );
}

export function OfferingSchedule({ offering }: { offering: Offering }) {
  return (
    <dl className="schedule">
      <div>
        <dt>مدرس</dt>
        <dd>
          <bdi dir="auto">{offering.instructor_label}</bdi>
        </dd>
      </div>
      <div>
        <dt>شروع دوره</dt>
        <dd>
          <time dateTime={offering.starts_at}>
            {tehranDate(offering.starts_at)}
          </time>
        </dd>
      </div>
      <div>
        <dt>پایان دوره</dt>
        <dd>
          <time dateTime={offering.ends_at}>
            {tehranDate(offering.ends_at)}
          </time>
        </dd>
      </div>
      <div>
        <dt>مهلت ثبت‌نام</dt>
        <dd>
          <time dateTime={offering.enrollment_deadline}>
            {tehranDate(offering.enrollment_deadline)}
          </time>
        </dd>
      </div>
      <div>
        <dt>هزینهٔ این نوبت</dt>
        <dd className="price">{rialPrice(offering.price_irr)}</dd>
      </div>
    </dl>
  );
}

export function CatalogUnavailable({ retry }: { retry: string }) {
  return (
    <section
      className="notice"
      role="alert"
      aria-labelledby="catalog-unavailable-title"
    >
      <h2 id="catalog-unavailable-title">دریافت دوره‌ها ممکن نیست</h2>
      <p>ارتباط با سرویس برقرار نیست. کمی بعد دوباره تلاش کنید.</p>
      <form action={retry} method="get">
        <button className="refresh" type="submit">
          تلاش دوباره
        </button>
      </form>
    </section>
  );
}

export function CatalogEmpty() {
  return (
    <section className="notice" role="status">
      <h2>هنوز نوبتی برای ثبت‌نام باز نیست</h2>
      <p>برای دیدن زمان‌بندی دوره‌های آینده، دوباره به این صفحه سر بزنید.</p>
    </section>
  );
}
