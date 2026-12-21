# قراردادهای مهندسی

## محیط و ابزار

توسعهٔ مرجع روی Linux و در ویندوز با WSL2 و Docker Desktop با Linux containers پس از بررسی شرایط مجوز و دسترسی است. جایگزین، VM لینوکس در VirtualBox با Docker Engine و Compose v2 است. کلون موجود روی D را می‌توان از PowerShell استفاده کرد. در WSL مسیر متناظر /mnt/d/aha-temp/platform است. در صورت کندی bind mount، کلون مستقل روی فایل‌سیستم Linux بسازید و همگام‌سازی را با Git انجام دهید. از دو محیط هم‌زمان در یک working tree ننویسید. virtualenv و node_modules بین سیستم‌عامل‌ها مشترک نباشند.

- نسخه‌های پشتیبانی‌شدهٔ Python، Node LTS، PostgreSQL، Django LTS و Next.js را در PLT-001 با جدول سازگاری و تاریخ پایان پشتیبانی ثبت کنید. Python با uv و uv.lock، وب با pnpm و pnpm-lock.yaml، نسخهٔ package manager مشخص، CI با نصب frozen. imageهای پایه با نسخه و digest، به‌روزرسانی با PR مستقل.
- UTF-8، LF، نام مسیرهای انگلیسی با حروف کوچک، شناسه و پیام commit انگلیسی، مستندات محصول فارسی. Python با Ruff format/check، type hints و mypy با django-stubs. pytest و pytest-django روی PostgreSQL واقعی. TypeScript strict، ESLint، Prettier، Vitest و Testing Library. Playwright برای مسیر کامل. k6 برای API. نسخه‌ها پس از آزمون سازگاری قفل شوند.
- تست‌ها و validation نزدیک مالک منطق باشند. view نازک، ورودی allowlist، خطای قابل ردیابی و بدون stack trace عمومی. dependency تازه با دلیل، مجوز، مالک نگهداری و راه حذف. schema با drf-spectacular و کلاینت با openapi-typescript تولید شود. فایل تولیدی دستی ویرایش نشود.
- migration همراه تغییر مدل و تست ارتقا از نسخهٔ قبلی باشد. تغییر پرریسک در چند انتشار با expand، backfill قابل ادامه، تغییر خواندن و سپس contract. دادهٔ حساس در fixture، screenshot و trace ممنوع.
- فایل‌های محلی، کلید، dump، cache، ویدئو و خروجی حجیم وارد Git نشوند. .env.example فقط شامل placeholder و شرح required یا optional. تنظیم ناقص حساس در تولید startup را متوقف کند.

## رابط فارسی

html با lang=fa و dir=rtl، CSS logical properties، متن کاربر با dir=auto یا bdi، کد و ترمینال و مسیر فایل LTR و قابل کپی بدون تغییر. ارقام فارسی و عربی برای فیلدهای عددی به ASCII نرمال شوند. رمز و کد را تغییر ندهید. تاریخ ذخیرهٔ UTC، API با ISO 8601 و offset، نمایش شمسی Asia/Tehran با ذکر منطقه. مبلغ با جداکننده و نام واحد، رسید شامل ریال دقیق. فایل فونت و دارایی لازم برای خرید و کلاس با مجوز مناسب داخلی میزبانی شوند.

رابط responsive با توکن رنگ، فاصله و تایپوگرافی مشترک. هدف WCAG 2.2 AA، navigation با صفحه‌کلید، focus قابل دیدن، پیام خطا متصل به فیلد، وضعیت قابل فهم بدون رنگ. حالت خالی، انتظار، خطا، قطع ارتباط، پرداخت در حال بررسی و نشست منقضی را طراحی کنید. برچسب قیمت، تاریخ و متن ترکیبی مانند «برد STM32 و مسیر /dev/ttyUSB0» را در عرض ۳۶۰ و دسکتاپ بررسی کنید.
