import type { components } from "./schema";

export type Offering = components["schemas"]["Offering"];
export type OfferingPage = components["schemas"]["OfferingPage"];
export type Course = components["schemas"]["Course"];

export type CatalogResult<T> =
  | { state: "ok"; data: T }
  | { state: "missing" }
  | { state: "unavailable" };

async function read<T>(base: string | undefined, path: string): Promise<CatalogResult<T>> {
  if (!base) return { state: "unavailable" };
  try {
    const response = await fetch(new URL(path, base), {
      cache: "no-store",
      signal: AbortSignal.timeout(3500),
    });
    if (response.status === 404) return { state: "missing" };
    if (!response.ok) return { state: "unavailable" };
    return { state: "ok", data: (await response.json()) as T };
  } catch {
    return { state: "unavailable" };
  }
}

export function getOfferings(base: string | undefined, page = 1) {
  return read<OfferingPage>(base, `/api/v1/offerings/?page=${page}`);
}

export function getCourse(base: string | undefined, slug: string) {
  return read<Course>(base, `/api/v1/courses/${encodeURIComponent(slug)}/`);
}
