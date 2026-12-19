# غصن 🌿 — Urban Jungle Plant Shop

متجر نباتات بواجهة عربية واتجاه RTL، مع مرشد يقترح النبات المناسب لظروف المكان. يجمع المشروع متجر PHP وMySQL مع خدمة ترشيح Python تستخدم Gemini عند توفره وموديل Sentence Transformers محليًا.

## المحتويات

- [المزايا](#المزايا)
- [التقنيات](#التقنيات)
- [هيكل المشروع](#هيكل-المشروع)
- [تدفق الترشيح والشراء](#تدفق-الترشيح-والشراء)
- [قاعدة البيانات](#قاعدة-البيانات)
- [واجهات الخدمة](#واجهات-الخدمة)
- [صور الواجهة](#صور-الواجهة)
- [التشغيل المحلي](#التشغيل-المحلي)

## المزايا

| الميزة | التفاصيل |
|---|---|
| مرشد النباتات | يحلل وصف المستخدم ويقارن الحرارة والرطوبة والإضاءة وشرط ملاءمة الحيوانات الأليفة |
| الترشيح المحلي | يستخدم نموذجًا متعدد اللغات عند تعذر Gemini |
| كتالوج المتجر | عرض المنتجات والبحث والفلترة حسب الإضاءة والعناية والسعر |
| السلة | إضافة المنتجات وتعديل الكمية وحساب الإجمالي |
| الطلبات | نموذج توصيل وحفظ الطلبات وعناصرها في MySQL |
| الإدارة | صفحات لإدارة المنتجات وعرض الطلبات |
| العرض المتجاوب | واجهة مناسبة للكمبيوتر والهاتف |

## التقنيات

| الجزء | التقنية |
|---|---|
| الواجهة | HTML، CSS، JavaScript، Bootstrap RTL، Tailwind |
| خادم المتجر | PHP 8 وApache |
| قاعدة البيانات | MySQL / MariaDB عبر XAMPP |
| الترشيح | Python، Sentence Transformers، Gemini اختياري |

## هيكل المشروع

```text
urban-jungle-plant-shop/
├── index.html           الصفحة الرئيسية والمرشد
├── shop.html            الكتالوج والسلة
├── login.html           صفحة الحساب
├── admin.html           لوحة الإدارة
├── about.html           عن المشروع
├── api/                 خدمات المتجر
├── includes/            ملفات PHP المشتركة
├── database/            مخطط القاعدة وإضافة جداول المتجر
├── assets/              التنسيقات والواجهات التفاعلية
├── app/                 خادم Python والموديل والترشيح
├── scripts/             تنزيل الموديل المحلي
└── docs/screenshots/    صور توضيحية للواجهة
```

## تدفق الترشيح والشراء

```mermaid
flowchart LR
    A[وصف المستخدم وظروف المكان] --> B[خادم Python]
    B --> C[Gemini عند توفره]
    B --> D[الموديل المحلي عند الحاجة]
    C --> E[ترتيب النباتات]
    D --> E
    E --> F[عرض النتيجة وربطها بالمتجر]
    F --> G[كتالوج وسلة]
    G --> H[حفظ الطلب في MySQL]
```

## قاعدة البيانات

```mermaid
erDiagram
    clients ||--o{ orders : places
    orders ||--|{ order_items : contains
    products ||--o{ order_items : appears_in
    products {
        int id PK
        varchar name
        decimal price
        varchar light
        varchar difficulty
    }
    orders {
        int id PK
        int user_id FK
        decimal total
        varchar status
    }
    order_items {
        int id PK
        int order_id FK
        int product_id FK
        decimal unit_price
        int quantity
    }
```

يحتوي `database/schema.sql` على مخطط التثبيت الجديد. يضيف `database/storefront.sql` جداول المتجر وبيانات المنتجات الأولية إلى قاعدة المشروع القائمة. راجع المخطط قبل استخدامه مع قاعدة تحتوي بيانات.

## واجهات الخدمة

| المسار | الوظيفة |
|---|---|
| `POST http://127.0.0.1:8000/api/recommend` | ترشيح نبات حسب الوصف والظروف |
| `api/products.php` | عرض المنتجات وإدارتها |
| `api/cart.php` | قراءة السلة وتحديثها |
| `api/orders.php` | حفظ الطلبات وعرضها |
| `api/auth.php` | خدمات الحسابات |

## صور الواجهة

الصور التالية لقطات توضيحية من [واجهة المشروع المرجعي](https://github.com/Abdolah-2a/urban-jungle-plant-shop) التي بُني عليها المتجر. قد تختلف تفاصيل مرشد Python في النسخة الحالية.

| الصفحة الرئيسية | المتجر |
|---|---|
| ![المرشد](docs/screenshots/home.png) | ![المتجر](docs/screenshots/shop.png) |

| الفلاتر | السلة |
|---|---|
| ![الفلاتر](docs/screenshots/shop-filters.png) | ![السلة](docs/screenshots/cart.png) |

<details>
<summary>العرض على الهاتف</summary>

| الكتالوج | السلة |
|---|---|
| ![كتالوج الهاتف](docs/screenshots/mobile-shop.png) | ![سلة الهاتف](docs/screenshots/mobile-cart.png) |

</details>

## التشغيل المحلي

المتطلبات هي XAMPP وPython 3.10 أو أحدث.

1. شغّل Apache وMySQL في XAMPP، وجهّز قاعدة البيانات من ملف المخطط المناسب لحالتك.
2. جهّز إعدادات المشروع المحلية باستخدام `.env.example` قالبًا. لا تنشر ملف `.env` الفعلي.
3. ضع ملفات واجهة PHP في مجلد الموقع داخل XAMPP.
4. من مجلد المشروع شغّل أوامر Python التالية.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.download_model
.\.venv\Scripts\python.exe -m app.server
```

افتح `http://localhost/plant-guide/` إذا كان اسم مجلد الموقع `plant-guide`. تعمل خدمة الترشيح على المنفذ `8000`. قالب المشروع يستخدم منفذ MySQL المحلي `3307`.

ملفات الموديل والكاش وبيئة Python غير مرفقة بالمستودع، وتُنشأ محليًا. يحتاج تنزيل الموديل الأول إلى الإنترنت. تتطلب خدمة Gemini اتصالًا عند استخدامها.