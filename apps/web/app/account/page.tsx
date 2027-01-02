"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

export default function AccountPage() {
  const [profile, setProfile] = useState<{
    id?: string;
    email?: string;
    csrf?: string;
  }>();
  const [failed, setFailed] = useState(false);
  const [invitation, setInvitation] = useState("");
  const [notice, setNotice] = useState("");
  const [teaching, setTeaching] = useState<
    { id: string; title: string; instructor_label: string }[]
  >([]);
  useEffect(() => {
    function readInvitation() {
      const fragment = new URLSearchParams(window.location.hash.slice(1)).get(
        "invite",
      );
      if (fragment) {
        sessionStorage.setItem("pending-invitation", fragment);
        history.replaceState(null, "", "/account");
      }
      setInvitation(sessionStorage.getItem("pending-invitation") ?? "");
    }
    readInvitation();
    window.addEventListener("hashchange", readInvitation);
    fetch("/api/v1/me/", { cache: "no-store" })
      .then(async (response) => {
        if (response.status !== 200 && response.status !== 401)
          throw new Error();
        const result = await response.json();
        setProfile(result);
        if (result.id) {
          const assigned = await fetch("/api/v1/teaching/", {
            cache: "no-store",
          });
          if (!assigned.ok) throw new Error();
          setTeaching((await assigned.json()).results);
        }
      })
      .catch(() => setFailed(true));
    return () => window.removeEventListener("hashchange", readInvitation);
  }, []);
  return (
    <main className="catalog">
      <nav aria-label="راهبری حساب">
        <Link href="/courses">دوره‌ها</Link>
      </nav>
      <h1>حساب کاربری</h1>
      {failed ? (
        <p role="alert">ارتباط برقرار نشد. صفحه را دوباره بارگذاری کنید.</p>
      ) : !profile ? (
        <p role="status">در حال دریافت حساب…</p>
      ) : profile.id ? (
        <section className="offering">
          <h2>اطلاعات حساب</h2>
          {invitation && (
            <form
              onSubmit={async (event) => {
                event.preventDefault();
                try {
                  const response = await fetch("/auth/invitations/accept/", {
                    method: "POST",
                    body: new FormData(event.currentTarget),
                  });
                  if (!response.ok) throw new Error();
                  sessionStorage.removeItem("pending-invitation");
                  setInvitation("");
                  setNotice(
                    "دعوت پذیرفته شد؛ نوبت‌های تخصیص‌یافته پس از بارگذاری دوباره نمایش داده می‌شوند.",
                  );
                } catch {
                  setNotice("دعوت معتبر نیست یا در دسترس نیست.");
                }
              }}
            >
              <input
                type="hidden"
                name="csrfmiddlewaretoken"
                value={profile.csrf}
              />
              <input type="hidden" name="secret" value={invitation} />
              <button type="submit">پذیرش دعوت تدریس</button>
            </form>
          )}
          {notice && <p role="status">{notice}</p>}
          <p>
            ایمیل: <bdi>{profile.email}</bdi>
          </p>
          <p>
            شناسه: <bdi>{profile.id}</bdi>
          </p>
          <form action="/auth/logout/" method="post">
            <input
              type="hidden"
              name="csrfmiddlewaretoken"
              value={profile.csrf}
            />
            <button type="submit">خروج از حساب</button>
          </form>
          <h2>نوبت‌های تدریس من</h2>
          {teaching.length === 0 ? (
            <p>نوبتی برای تدریس به شما تخصیص داده نشده است.</p>
          ) : (
            <ul>
              {teaching.map((item) => (
                <li key={item.id}>
                  <Link href={`/teaching/${item.id}`}>
                    <bdi>{item.title}</bdi> — <bdi>{item.instructor_label}</bdi>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      ) : (
        <section className="offering">
          <h2>ورود و ثبت‌نام</h2>
          <p>
            ثبت‌نام، تأیید ایمیل و بازیابی دسترسی در صفحهٔ امن ورود انجام می‌شود.
          </p>
          <a href="/auth/login/">ورود، ثبت‌نام یا بازیابی دسترسی</a>
        </section>
      )}
    </main>
  );
}
