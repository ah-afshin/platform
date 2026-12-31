import { notFound } from "next/navigation";
import { getCourse } from "@platform/api-client";
import {
  AuthoredText,
  CatalogNav,
  CatalogUnavailable,
  OfferingSchedule,
} from "../../../components/catalog";

export const dynamic = "force-dynamic";
export const metadata = { title: "جزئیات دوره" };

export default async function CoursePage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const result = await getCourse(process.env.API_BASE_URL, slug);
  if (result.state === "missing") notFound();
  if (result.state === "unavailable")
    return (
      <main className="catalog">
        <CatalogNav />
        <h1>جزئیات دوره</h1>
        <CatalogUnavailable retry={`/courses/${encodeURIComponent(slug)}`} />
      </main>
    );
  const course = result.data;
  return (
    <main className="catalog">
      <CatalogNav />
      <header>
        <h1>
          <AuthoredText text={course.title} />
        </h1>
        <p className="authored">
          <AuthoredText text={course.summary} />
        </p>
      </header>
      <div className="course-content">
        <section className="content-section">
          <h2>پیش‌نیازها</h2>
          <p className="authored">
            <AuthoredText text={course.prerequisites} />
          </p>
        </section>
        <section className="content-section">
          <h2>سرفصل دوره</h2>
          <p className="authored">
            <AuthoredText text={course.syllabus} />
          </p>
        </section>
      </div>
      <h2 className="offerings-heading">نوبت‌های باز این دوره</h2>
      <div className="comparison">
        {course.offerings.map((offering) => (
          <article
            key={offering.id}
            className="offering"
            aria-label="نوبت دوره"
          >
            <OfferingSchedule offering={offering} />
          </article>
        ))}
      </div>
    </main>
  );
}
