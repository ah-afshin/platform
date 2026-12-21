# معماری هدف و مسیر وابستگی

~~~mermaid
flowchart TD
 B[Browser] --> C[Caddy HTTPS]
 C --> W[Next.js web]
 C --> A[Django API and admin]
 W --> A
 B --> K[Keycloak]
 A --> K
 K --> I[(Identity DB)]
 A --> P[(Platform PostgreSQL)]
 A --> G[Iran payment adapter]
 A --> L[Classroom adapter]
 L --> M[BigBlueButton]
 B -->|WebRTC| M
 P --> T[Outbox dispatcher]
 T --> R[Redis]
 R --> J[Celery worker]
 J --> P
 J --> N[Domestic notifications]
~~~

وب و API یک origin عمومی دارند. مسیرهای /api/v1/، /auth/ و پنل داخلی به Django و صفحات به Next.js می‌رسند. هویت و رسانه دامنه‌های جدا دارند. مرورگر رسانه را از مسیر عمومی وب عبور نمی‌دهد. کلیدهای BBB و PSP فقط در سمت سرور در دسترس adapter مربوط‌اند. دادهٔ خصوصی SSR کش عمومی نمی‌شود.

## شکل مخزن در آینده

~~~text
apps/web/                 public, student, teaching, staff UI
apps/api/config/          settings, urls, worker configuration
apps/api/modules/         business domains
apps/api/integrations/    OIDC, classroom, gateway, notification adapters
packages/api-client/      generated TypeScript client
packages/ui/              shared UI when reuse is demonstrated
contracts/openapi/        exported, versioned schema
infrastructure/           compose, proxy, ansible, monitoring
tests/                    system, e2e, load, recovery
docs/                     decisions, contracts, tasks, runbooks
skills/                   portable workflows
.github/workflows/        CI and later delivery
~~~

این درخت هدف است. پوشه‌های خالی و سرویس‌های بدون مصرف ساخته نشوند. worker از همان image و منطق هسته با فرمان جدا اجرا می‌شود. دیتابیس Keycloak با کاربر و پایگاه مستقل می‌تواند در آغاز روی همان سرور PostgreSQL باشد. هیچ query یا FK به جدول‌های خصوصی Keycloak وجود ندارد.

## مرز ماژول‌ها

| مالک | داده و عملیات انحصاری | مصرف‌کننده |
|---|---|---|
| accounts | Account، هویت بیرونی، پروفایل، وضعیت مدرس | همه از طریق شناسه و policy |
| catalog | Course، Offering، TeachingAssignment، ظرفیت و انتشار | کاتالوگ عمومی، ثبت‌نام، جلسات |
| enrollments | Hold، Enrollment، حق دسترسی و سیاست ظرفیت | خرید و درخواست ورود |
| billing | Order، PaymentAttempt، Refund، دفتر مالی و تطبیق | پنل فروش و گزارش مدرس |
| classrooms | Session، شناسهٔ اتاق و صدور درخواست ورود | دانشجو و مدرس |
| notifications | ترجیحات و نتیجهٔ تحویل | مصرف رویدادها |
| audit | ثبت تغییرات حساس و شواهد پشتیبانی | دسترسی محدود مدیر مجاز |

در هر ماژول models برای قیود، services برای فرمان، selectors برای خواندن، policies برای مجوز، api برای validation و انتقال HTTP و tests برای رفتار. view، serializer، admin و job همگی از همان سرویس استفاده کنند. وابستگی به API عمومی ماژول، بدون دست‌کاری مستقیم مدل ماژول دیگر. FK داخل هسته با سیاست حذف صریح مجاز است. orchestration خرید در لایهٔ کاربرد، ترتیب قفل‌ها ثابت و بدون import چرخشی. در PR مرزها با تست import بررسی شوند.

تماس شبکه‌ای خارج از تراکنش طولانی انجام شود. تغییر وضعیت و outbox در یک تراکنش، ارسال پس از commit، مصرف idempotent با event_id یکتا، retry محدود و صف بررسی خطا. از پیام‌رسان برای تضمین ظرفیت استفاده نکنید. ابتدا پردازش هم‌زمان برای نیازهای ساده کافی است.

## رشد

پیش از جداسازی سرویس، query، index، مصرف حافظه، صف، p95 و هزینهٔ شبکه را اندازه بگیرید. ابتدا فایل و state محلی را از replica خارج کنید، اتصال دیتابیس را محدود کنید، سپس worker و web را مستقل زیاد کنید. برای استخراج یک ماژول، مالک داده، سازگاری API، مهاجرت تدریجی، مشاهده‌پذیری، تست قرارداد و راه برگشت باید روشن باشند.
