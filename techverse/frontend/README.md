# TechVerse Frontend 🚀

واجهة المستخدم لمنصة TechVerse - النظام البيئي التقني الموحد. تم بناء التطبيق باستخدام React 18, TypeScript, Tailwind CSS, و Framer Motion.

## 📋 الميزات

- **تصميم متجاوب** يعمل على جميع الأجهزة
- **تأثيرات حركية متقدمة** باستخدام Framer Motion
- **هوية بصرية فريدة** تجسد التقنية والاستدامة
- **إمكانية وصول كاملة** (WCAG 2.1 compliant)
- **أداء فائق** مع تحسينات شاملة

## 🛠️ التقنيات المستخدمة

- **React 18** - مكتبة واجهة المستخدم
- **TypeScript** - كتابة آمنة للنوع
- **Tailwind CSS** - إطار عمل CSS
- **Framer Motion** - مكتبة الحركات
- **React Router** - إدارة المسارات
- **Vite** - أداة البناء
- **Docker** - حاويات التطبيق

## 🚀 البدء السريع

### المتطلبات المسبقة

- Node.js 18+
- npm أو yarn
- Git

### التثبيت المحلي

```bash
# استنساخ المستودع
git clone https://github.com/techverse/techverse.git
cd techverse/frontend

# تثبيت التبعيات
npm install

# تشغيل التطبيق في وضع التطوير
npm run dev
```

سيتم فتح التطبيق على http://localhost:3000

### بناء التطبيق للإنتاج

```bash
# بناء التطبيق
npm run build

# معاينة الإصدار النهائي
npm run preview
```

## 📁 هيكل المشروع

```
src/
├── components/          # المكونات الرئيسية
│   ├── layout/         # التخطيط (Header, Footer)
│   ├── common/         # مكونات مشتركة
│   └── sections/       # أقسام الصفحات
├── pages/              # صفحات التطبيق
├── hooks/              # Custom Hooks
├── utils/              # أدوات مساعدة
├── styles/             # ملفات CSS
├── assets/             # الصور، الأيقونات
└── types/              # تعريفات TypeScript
```

## 🎨 نظام التصميم

### الألوان

| اللون | الاستخدام | HEX |
|-------|-----------|-----|
| TechVerse Dark | خلفيات رئيسية | #0A2463 |
| TechVerse Sky | عناصر تفاعلية | #3E92CC |
| TechVerse Teal | أزرار/نجاح | #2A9D8F |
| TechVerse Gold | تنبيهات/مكافآت | #E9C46A |

### الخطوط

- **Inter** - للنصوص الرئيسية
- **Space Mono** - للأكواد
- **Bebas Neue** - للعناوين الضخمة

## 🐳 النشر باستخدام Docker

### بناء الصورة

```bash
docker build -t techverse-frontend .
```

### تشغيل الحاوية

```bash
docker run -p 3000:80 techverse-frontend
```

### استخدام Docker Compose

```bash
# تشغيل التطبيق كاملاً
cd ..
docker-compose up -d
```

## 🌐 النشر على المنصات السحابية

### Vercel (مستحسن)

1. انشئ حساب على [Vercel](https://vercel.com)
2. ربط المستودع مع GitHub
3. النشر التلقائي عند كل push

### Netlify

1. انشئ حساب على [Netlify](https://netlify.com)
2. اسحب ملفات البناء إلى Netlify
3. تكوين النطاق المخصص

### Railway

1. انشئ حساب على [Railway](https://railway.app)
2. ربط المستودع
3. تكوين متغيرات البيئة

## 🔧 الإعدادات المتقدمة

### متغيرات البيئة

أنشئ ملف `.env` في مجلد frontend:

```env
VITE_API_URL=http://localhost:8000
VITE_APP_ENVIRONMENT=development
VITE_APP_VERSION=1.0.0
```

### تكوين Tailwind CSS

يمكن تعديل إعدادات التصميم في `tailwind.config.js`:

```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        'techverse': {
          dark: '#0A2463',
          sky: '#3E92CC',
          // ... إلخ
        }
      }
    }
  }
}
```

## 🧪 الاختبارات

```bash
# اختبارات الوحدة
npm run test

# اختبارات النوع
npm run type-check

# فحص الكود
npm run lint
```

## 🤝 المساهمة

1. Fork المستودع
2. إنشاء فرع للميزة (`git checkout -b feature/AmazingFeature`)
3. Commit التغييرات (`git commit -m 'Add AmazingFeature'`)
4. Push إلى الفرع (`git push origin feature/AmazingFeature`)
5. فتح Pull Request

## 📞 الدعم

للأسئلة والدعم:
- 📧 البريد: support@techverse.com
- 💬 Discord: [انضم إلى السيرفر](https://discord.gg/techverse)
- 🐛 الإبلاغ عن مشاكل: [GitHub Issues](https://github.com/techverse/techverse/issues)

## 📄 الترخيص

هذا المشروع مرخص تحت رخصة MIT. انظر ملف [LICENSE](../LICENSE) للتفاصيل.

---

**TechVerse Frontend** - حيث يلتقي الجمال مع الوظيفة في واجهة مستخدم مستقبلية ✨