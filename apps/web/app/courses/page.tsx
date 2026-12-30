import Link from "next/link";
import { notFound } from "next/navigation";
import { getOfferings } from "@platform/api-client";
import {
  AuthoredText,
  CatalogEmpty,
  CatalogNav,
  CatalogUnavailable,
  OfferingSchedule,
} from "../../components/catalog";

export const dynamic = "force-dynamic";
export const metadata = { title: "دوره‌های آموزشی" };

export default async function CoursesPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string }>;
}) {
  const query = await searchParams;
  if (query.page && !/^[1-9][0-9]{0,8}$/.test(query.page)) notFound();
  const page = Number(query.page ?? 1);
  const result = await getOfferings(process.env.API_BASE_URL, page);
  if (result.state === "missing") notFound();
  return (
    <main className="catalog">
      <CatalogNav />
      <header>
        <h1>دوره‌های آموزشی</h1>
        <p>زمان‌بندی و هزینهٔ نوبت‌های باز را مقایسه کنید.</p>
      </header>
      {result.state === "unavailable" ? (
        <CatalogUnavailable retry="/courses" />
      ) : result.data.results.length === 0 ? (
        <CatalogEmpty />
      ) : (
        <>
          <div className="offering-list">
            {result.data.results.map((offering) => (
              <article key={offering.id} className="offering">
                <h2>
                  <Link
                    href={`/courses/${offering.course_slug}`}
                    prefetch={false}
                  >
                    <AuthoredText text={offering.course_title} />
                  </Link>
                </h2>
                <p>
                  <AuthoredText text={offering.course_summary} />
                </p>
                <OfferingSchedule offering={offering} />
                <Link
                  className="detail-link"
                  href={`/courses/${offering.course_slug}`}
                  prefetch={false}
                >
                  سرفصل و مقایسهٔ نوبت‌ها
                </Link>
              </article>
            ))}
          </div>
          <nav className="pagination" aria-label="صفحه‌بندی دوره‌ها">
            {result.data.previous && (
              <Link
                href={`/courses?page=${result.data.previous}`}
                prefetch={false}
              >
                صفحهٔ قبل
              </Link>
            )}
            {result.data.next && (
              <Link href={`/courses?page=${result.data.next}`} prefetch={false}>
                صفحهٔ بعد
              </Link>
            )}
          </nav>
        </>
      )}
    </main>
  );
}
