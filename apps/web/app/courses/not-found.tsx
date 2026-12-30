import Link from "next/link";

export default function NotFound() {
  return (
    <main>
      <h1>دوره پیدا نشد</h1>
      <p>این نشانی در دسترس نیست یا نوبت بازی ندارد.</p>
      <Link href="/courses" prefetch={false}>
        بازگشت به دوره‌ها
      </Link>
    </main>
  );
}
