"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { tehranDate } from "../lib/format";

type Offering = {
  id: string;
  title: string;
  instructor_label: string;
  starts_at: string;
  ends_at: string;
};

export function TeachingDetail({ id }: { id: string }) {
  const [offering, setOffering] = useState<Offering>();
  const [status, setStatus] = useState("loading");
  useEffect(() => {
    fetch(`/api/v1/teaching/${encodeURIComponent(id)}/`, { cache: "no-store" })
      .then(async (response) => {
        if (response.status === 401) {
          setStatus("login");
          return;
        }
        if (response.status === 404) {
          setStatus("missing");
          return;
        }
        if (!response.ok) throw new Error();
        const data = await response.json();
        setOffering(data.results[0]);
        setStatus("ready");
      })
      .catch(() => setStatus("unavailable"));
  }, [id]);
  return (
    <main className="catalog">
      <nav aria-label="راهبری تدریس">
        <Link href="/account">حساب کاربری</Link>
        <Link href="/courses">دوره‌ها</Link>
      </nav>
      <h1>نوبت تدریس</h1>
      {status === "loading" ? (
        <p role="status">در حال دریافت نوبت…</p>
      ) : status === "login" ? (
        <p role="alert">
          نشست شما پایان یافته است.{" "}
          <Link href="/account">دوباره وارد شوید.</Link>
        </p>
      ) : status === "missing" ? (
        <p role="alert">نوبت در دسترس نیست.</p>
      ) : status === "unavailable" ? (
        <p role="alert">ارتباط برقرار نشد؛ صفحه را دوباره بارگذاری کنید.</p>
      ) : (
        offering && (
          <section className="offering">
            <h2>
              <bdi>{offering.title}</bdi>
            </h2>
            <p>
              مدرس: <bdi>{offering.instructor_label}</bdi>
            </p>
            <p>
              شروع:{" "}
              <time dateTime={offering.starts_at}>
                {tehranDate(offering.starts_at)}
              </time>
            </p>
            <p>
              پایان:{" "}
              <time dateTime={offering.ends_at}>
                {tehranDate(offering.ends_at)}
              </time>
            </p>
            <p>این نمایش فقط خواندنی است.</p>
          </section>
        )
      )}
    </main>
  );
}
