# تثبيت نظام إدارة العيادة (نسخة تجريبية)

> **تنبيه مهم:** هذه نسخة **للتجربة فقط**. استخدم **مرضى وهميين فقط** ولا تسجّل بيانات مرضى حقيقية، لأن النسخة لا تحتوي بعد على تسجيل دخول ولا نسخ احتياطي تلقائي.

## المطلوب
- Windows 10 أو 11 (64-bit)
- اتصال بالإنترنت أثناء التثبيت فقط
- 3 جيجا مساحة فارغة على الأقل

## الخطوة 1: تثبيت Python
1. حمّل Python من [python.org/downloads/windows](https://www.python.org/downloads/windows/) (الإصدار 3.12 أو أحدث، 64-bit).
2. في أول شاشة علّم **Add python.exe to PATH** ثم اضغط **Install Now**.

## الخطوة 2: تثبيت MySQL و Workbench
1. حمّل **MySQL Server** (ملف MSI) من [dev.mysql.com/downloads/mysql](https://dev.mysql.com/downloads/mysql/) وثبّته بالاختيار **Typical**.
2. في شاشات الإعداد: `Development Computer`، المنفذ `3306`، واكتب **كلمة سر لحساب root واحتفظ بها**، وفعّل تشغيل MySQL كخدمة (Windows Service) مع بداية ويندوز.
3. حمّل وثبّت **MySQL Workbench** من [dev.mysql.com/downloads/workbench](https://dev.mysql.com/downloads/workbench/).

## الخطوة 3: فك ضغط البرنامج
فك الضغط في مسار قصير بلا مسافات، مثل `C:\clinic-system`.

## الخطوة 4: تجهيز المكتبات
اضغط مرتين على **setup.bat** وانتظر (قد يستغرق دقائق إن كان الإنترنت بطيئًا). يجب أن تظهر كلمة `Done` في النهاية، وسيُنشأ ملف باسم `.env`.

## الخطوة 5: إنشاء قاعدة البيانات
في Workbench، ادخل بحساب `root` ثم:
1. من **File > Open SQL Script** افتح `database/schema.sql` واضغط أيقونة البرق ⚡ للتشغيل.
2. افتح `database/create_app_user.sql` وغيّر كلمة `CHANGE_ME_PASSWORD` (في **مكانين**) إلى كلمة سر جديدة تختارها، من حروف وأرقام والرمزين `!` و`_` فقط، بلا علامات اقتباس ولا مسافات. اضغط ⚡ للتشغيل. **لا تحفظ الملف بالكلمة الجديدة.**

## الخطوة 6: ربط البرنامج بقاعدة البيانات
افتح ملف `.env` بالـ Notepad (كليك يمين ثم Open with) واكتب نفس كلمة السر بين علامتي الاقتباس:

```text
DB_PASSWORD="كلمة_السر_التي_اخترتها"
```

ثم احفظ الملف.

## الخطوة 7: التشغيل
اضغط مرتين على **run.bat**.

## تجربة ببيانات وهمية
لإضافة مرضى وهميين للتجربة، افتح الفولدر في Explorer، واكتب `powershell` في شريط العنوان واضغط Enter، ثم:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_fake_patients 500
```

وبعد التجربة امسحهم من Workbench (بحساب `root`):

```sql
DELETE FROM clinic_db.patients WHERE notes = '[TEST]';
```

## مشاكل شائعة
| المشكلة | الحل |
|---|---|
| `setup.bat` يقول إن Python غير موجود | ثبّت Python وعلّم `Add python.exe to PATH` ثم أعد التشغيل |
| شريط أحمر "تعذر الاتصال بقاعدة البيانات" | تأكد أن خدمة MySQL تعمل (`services.msc` ثم ابحث عن MySQL)، وأن كلمة السر في `.env` صحيحة |
| `Access denied for user 'clinic_app'` | كلمة السر في `.env` تختلف عن التي كتبتها في `create_app_user.sql` |
| أي خطأ آخر | أرسل ملف `logs\app.log` إلى المطوّرة |
