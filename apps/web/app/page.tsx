import Link from "next/link";

export const dynamic = "force-dynamic";

type Status = "ready" | "database" | "api";

async function getStatus(): Promise<Status> {
  const api = process.env.API_BASE_URL;
  if (!api) return "api";

  try {
    const response = await fetch(new URL("/health/ready", api), {
      cache: "no-store",
      signal: AbortSignal.timeout(3500),
    });
    const body: { status?: string; code?: string } = await response.json();

    if (response.ok && body.status === "ready") return "ready";
    if (response.status === 503 && body.code === "database_unavailable")
      return "database";
  } catch {
    return "api";
  }

  return "api";
}

const messages: Record<Status, string> = {
  ready: "سامانه آماده است",
  database: "پایگاه داده موقتاً در دسترس نیست",
  api: "ارتباط با سرویس برقرار نیست",
};

export default async function StatusPage() {
  const status = await getStatus();
  const apiAvailable = status !== "api";

  return (
    <main>
      <nav aria-label="راهبری اصلی">
        <Link href="/courses" prefetch={false}>
          مشاهدهٔ دوره‌ها
        </Link>
      </nav>
      <header>
        <p className="brand">پلتفرم آموزش زنده</p>
        <h1>وضعیت سامانه</h1>
      </header>
      <section aria-label="وضعیت سرویس‌ها">
        <p role="status" className="summary" data-state={status}>
          <span className="indicator" aria-hidden="true" />
          {messages[status]}
        </p>
        <dl>
          <div>
            <dt>
              سرویس ارتباطی <bdi dir="ltr">API</bdi>
            </dt>
            <dd>{apiAvailable ? "در دسترس" : "در دسترس نیست"}</dd>
          </div>
          <div>
            <dt>پایگاه داده</dt>
            <dd>
              {status === "ready"
                ? "در دسترس"
                : apiAvailable
                  ? "در دسترس نیست"
                  : "وضعیت نامشخص"}
            </dd>
          </div>
        </dl>
      </section>
      <form method="get" action="/">
        <button className="refresh" type="submit">
          بررسی دوباره
        </button>
      </form>
    </main>
  );
}
