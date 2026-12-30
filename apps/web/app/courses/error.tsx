"use client";
import { CatalogUnavailable } from "../../components/catalog";

export default function ErrorPage() {
  return (
    <main>
      <h1>دوره‌های آموزشی</h1>
      <CatalogUnavailable retry="/courses" />
    </main>
  );
}
