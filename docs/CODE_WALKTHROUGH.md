# NovaCart Code Walkthrough — شرح الكود ببساطة

> الهدف من الملف ده إن أي حد في الفريق يفتح الكود ويفهمه ويعرف يشرحه في المناقشة. الشرح بالمصري البسيط، ومعاه المصطلح التقني بالإنجليزي، وأمثلة من الملفات الحقيقية في الريبو.
>
> **مهم قبل ما نبدأ:** الريبو فيه جيلين من التطبيق:
> - **Current storefront:** Next.js + Prisma + PostgreSQL. ده مسار النشر الأحدث الموجود في `.github/workflows/deploy-nextjs.yml`.
> - **Legacy application:** Django REST Framework + Angular + Nginx. ملفات Docker وAnsible وWorkflow القديمة لسه موجودة كمسار قديم/بديل.
>
> كمان Ansible موجود ومكتوب فعليًا في الريبو، لكن Workflow نشر Next.js الحالي بيستخدم GitHub Actions + SSH + Docker Compose، ومش بيشغّل Ansible. وKubernetes وMonitoring أمثلة اختيارية، مش مسار الإنتاج الافتراضي.

## إزاي تستخدم الدليل؟

اقرأ كل جزء بالترتيب ده:
1. **الفكرة:** الأداة بتعمل إيه؟
2. **الكود:** السطور المهمة من الملف الحقيقي.
3. **شرح السطور:** كل سطر مسؤول عن إيه؟
4. **وقت التشغيل:** إيه اللي بيحصل لما الأمر يتنفذ؟
5. **اتكلم عنها:** إجابة قصيرة تقدر تقولها للجنة.

مش مطلوب تحفظ كل كلمة. افهم الرحلة: **Code → Image → Container → Database/Network → Health Check → Deployment**.

---

## 1) Docker — بنحوّل التطبيق لصورة قابلة للتشغيل

### الفكرة ببساطة
Docker بيحزم التطبيق والـ runtime والـ dependencies في **Image**. لما نشغّل الـ Image بتبقى **Container**.  
افتكرها كده: Dockerfile = وصفة التحضير، Image = المنتج الجاهز، Container = النسخة اللي شغالة.

### A. Dockerfile الخاص بالـ Next.js الحالي
الملف: `nextjs-storefront/Dockerfile`

أهم جزء من مرحلة البناء:

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install --no-audit --no-fund
COPY . .
ARG DATABASE_URL="postgresql://build:build@localhost:5432/build"
ENV DATABASE_URL=$DATABASE_URL
RUN npx prisma generate --schema prisma/postgresql/schema.prisma
RUN npm run build
```

شرح السطور:
- `FROM node:20-alpine AS builder`: نبدأ بصورة فيها Node.js 20 ونسمّي المرحلة builder. Alpine نسخة Linux خفيفة.
- `WORKDIR /app`: كل أوامر المرحلة دي هتتنفذ من مجلد /app داخل الصورة.
- `COPY package*.json ./`: ننقل ملفات تعريف الحزم والـ lockfile أولًا.
- `RUN npm install ...`: نثبت المكتبات المطلوبة. الخياران بيمنعوا رسائل التمويل ويقللوا تفاصيل الـ audit أثناء البناء.
- `COPY . .`: ننقل باقي ملفات المشروع.
- `ARG DATABASE_URL=...`: قيمة build-time لازمة لتوليد Prisma Client وقت البناء؛ دي قيمة بناء تجريبية وليست بيانات اتصال الإنتاج.
- `ENV DATABASE_URL=$DATABASE_URL`: نعرّف المتغير داخل بيئة مرحلة البناء.
- `RUN npx prisma generate ...`: نولّد Prisma Client من PostgreSQL schema عشان التطبيق يقدر يتعامل مع قاعدة البيانات.
- `RUN npm run build`: نبني تطبيق Next.js للإنتاج.

مرحلة التشغيل:

```dockerfile
FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup -S nextjs && adduser -S nextjs -G nextjs
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public
...
USER nextjs
EXPOSE 3000
ENV PORT=3000
CMD ["sh","-c","npm run prisma:migrate:deploy && npm run seed && node server.js"]
```

- بنبدأ مرحلة جديدة باسم runner. فصل البناء عن التشغيل بيخلّي صورة التشغيل ما تعتمدش على أدوات البناء كلها.
- `NODE_ENV=production`: نحدد إن التطبيق شغال في وضع الإنتاج.
- `addgroup/adduser`: ننشئ مستخدم مخصص للتطبيق بدل تشغيله بصلاحيات root.
- `COPY --from=builder ...`: ناخد ملفات التشغيل المطلوبة من مرحلة البناء فقط.
- `USER nextjs`: الأوامر التالية والتطبيق يشتغلوا بالمستخدم الأقل صلاحية.
- `EXPOSE 3000`: توثيق إن التطبيق بيستمع داخل الـ Container على المنفذ 3000؛ ده مش معناه نشره للعالم تلقائيًا.
- `CMD`: عند بدء الحاوية، يطبّق Prisma migrations، ثم يشغّل seed script، وبعدها يبدأ Next.js server.

**خلي بالك:** أمر التشغيل هنا بيشغّل seed عند بدء التطبيق. ما تقولش إن Docker بيعمل ده من نفسه؛ ده سلوك محدد في CMD.

### B. Dockerfile الخاص بالـ Django Backend القديم
الملف: `backend/Dockerfile`

```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /wheels
COPY requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r /wheels/requirements.txt
COPY . .
USER app
EXPOSE 8000
HEALTHCHECK ... CMD curl -fsS http://127.0.0.1:8000/api/health/ ...
ENTRYPOINT ["sh", "/app/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--config", "gunicorn.conf.py"]
```

- مرحلة builder بتجهّز Python wheels؛ يعني حزم جاهزة للتثبيت.
- مرحلة runtime بتثبت الحزم من الـ wheels اللي اتجهزت، بدل الاحتفاظ بأدوات البناء.
- قبل `USER app` الملف بينشئ مستخدم ومجموعة باسم app ويجهّز صلاحيات ملفات التطبيق.
- `EXPOSE 8000`: منفذ Gunicorn داخل الحاوية.
- `HEALTHCHECK`: Docker يختبر endpoint الصحة دوريًا. لو التطبيق مش بيرد بنجاح، حالة الحاوية تظهر unhealthy.
- `ENTRYPOINT` يشغّل سكريبت التجهيز، و`CMD` يحدد أمر Gunicorn الافتراضي لتشغيل Django.

### C. Dockerfile الخاص بالـ Angular + Nginx القديم
الملف: `frontend/Dockerfile`

- مرحلة `build` تستخدم Node 20 وتنفّذ `npm ci` اعتمادًا على package-lock عشان تثبيت متكرر ومتوافق.
- `npm run build -- --configuration production` يبني ملفات Angular للإنتاج.
- مرحلة `runtime` تبدأ من Nginx Alpine، مش Node؛ لأننا محتاجين نخدم ملفات static فقط.
- `COPY --from=build ...` ينقل ناتج Angular إلى مجلد ملفات Nginx.
- `HEALTHCHECK` يختبر `/healthz`.

**ليه Multi-stage؟** عشان نفصل أدوات البناء عن بيئة التشغيل ونقلل حجم وتعقيد الصورة النهائية.

### جرّب محليًا (بعد التأكد إن Docker شغال)
```bash
docker build -t novacart-nextjs:local ./nextjs-storefront
docker image ls
```
الأمر الأول يبني Image محلية. الأمر الثاني يعرض الصور الموجودة. بناء الصورة وحده لا ينشر الموقع على السيرفر.

**سؤال مناقشة:** إيه الفرق بين Image وContainer؟
**إجابة:** الـ Image قالب ثابت فيه التطبيق واعتمادياته، والـ Container نسخة شغالة من القالب ده.

---

## 2) Docker Compose — بنشغّل الخدمات مع بعض

### الفكرة
بدل ما نشغّل قاعدة البيانات والتطبيق كل واحد بأمر منفصل، Compose بيعرّف الخدمات والاتصال بينهم والـ volumes والـ health checks في YAML واحد.

### A. الـ Compose الحالي لـ Next.js
الملف: `nextjs-storefront/docker-compose.yml`

```yaml
services:
  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: novacart
      POSTGRES_USER: novacart
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?...}
    volumes: [postgres_data:/var/lib/postgresql/data]
```

- `services`: بداية تعريف الخدمات.
- `db`: اسم خدمة قاعدة البيانات، والتطبيق يقدر يوصل لها داخليًا بالاسم ده.
- `image`: صورة PostgreSQL 16 Alpine.
- `restart`: يحاول Docker يعيد تشغيلها بعد التوقف، إلا لو تم إيقافها يدويًا.
- `environment`: متغيرات تهيئة PostgreSQL.
- `POSTGRES_PASSWORD: ${...}`: لو كلمة المرور مش موجودة في ملف البيئة، Compose يوقف التشغيل برسالة واضحة بدل تشغيل قاعدة البيانات بإعداد ناقص.
- `volumes`: تخزين ملفات قاعدة البيانات في Volume دائم بدل ما تضيع مع حذف الـ Container.

خدمة التطبيق:

```yaml
  app:
    build: .
    environment:
      NODE_ENV: production
      DATABASE_URL: postgresql://novacart:${POSTGRES_PASSWORD}@db:5432/novacart?schema=public
    depends_on:
      db: {condition: service_healthy}
    ports: ["${APP_BIND_ADDRESS:-127.0.0.1}:${APP_HOST_PORT:-3000}:3000"]
    volumes: [uploads:/app/public/uploads]
volumes:
  postgres_data:
  uploads:
```

- `build: .`: ابنِ صورة التطبيق من Dockerfile الموجود في مجلد المشروع.
- `DATABASE_URL`: عنوان اتصال Prisma بقاعدة البيانات. لاحظ إن hostname هو `db`، وده اسم الخدمة على شبكة Compose، مش localhost.
- `depends_on: service_healthy`: انتظر لحد ما Health Check قاعدة البيانات ينجح قبل بدء التطبيق.
- `ports`: الصيغة هي host-address:host-port:container-port. الافتراضي يربط 127.0.0.1:3000 على السيرفر بمنفذ 3000 داخل الحاوية. Workflow النشر بيغيّر القيم وقت الـ cutover عشان يربط التطبيق على 0.0.0.0:80.
- `uploads`: يحافظ على الملفات المرفوعة خارج دورة حياة الحاوية.
- `volumes`: تعريف الـ named volumes اللي Compose هيستخدمها.

### B. الـ Compose القديم
الملف: `infrastructure/docker-compose.yml`

فيه 3 خدمات أساسية:
1. `db`: PostgreSQL.
2. `backend`: Django/Gunicorn، متصل بقاعدة البيانات، ومنفذه 8000 متاح داخل شبكة Compose.
3. `frontend`: Nginx بيخدم Angular ويمرر طلبات API للـ backend، وبينشر منفذ HTTP على الجهاز.

وفيه:
- شبكة Bridge باسم `novacart_network` للتواصل الداخلي.
- Volume باسم `novacart_postgres_data` لبيانات PostgreSQL.
- Volume باسم `novacart_media` لصور وملفات المنتجات.

**فرق مهم:** `expose` يتيح المنفذ للخدمات داخل شبكة Compose، بينما `ports` يعمل ربطًا بين منفذ الجهاز ومنفذ الحاوية.

### أوامر الفحص
```bash
docker compose -f nextjs-storefront/docker-compose.yml config
docker compose -f nextjs-storefront/docker-compose.yml ps
docker compose -f nextjs-storefront/docker-compose.yml logs app
```
الأول يراجع صحة صياغة Compose، الثاني يعرض حالة الخدمات، والثالث يعرض Logs التطبيق. الأوامر دي للفحص؛ تشغيلها على الإنتاج يتطلب ملف البيئة الصحيح والسياق المناسب.

**تحذير بيانات:** ما تستخدمش `docker compose down -v` على بيئة فيها بيانات مهمة؛ الخيار `-v` ممكن يحذف الـ volumes.

**سؤال مناقشة:** ليه استخدمنا Volume لقاعدة البيانات؟
**إجابة:** عشان بيانات PostgreSQL تفضل موجودة حتى لو أعدنا إنشاء الـ Container.

---

## 3) PostgreSQL + Prisma — تخزين البيانات والتعامل معاها

### الفكرة
PostgreSQL هي قاعدة البيانات. Prisma هي طبقة ORM بتساعد كود TypeScript يتعامل مع الجداول باستخدام Client مولّد من Schema.

### ملف Schema الحالي
الملف: `nextjs-storefront/prisma/postgresql/schema.prisma`

```prisma
generator client {
  provider = "prisma-client-js"
  output   = "../../src/generated/prisma"
}
datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}
```

- `generator`: بيحدد نوع Prisma Client ومكان الملفات المتولدة.
- `datasource`: بيحدد إن قاعدة البيانات PostgreSQL، وبيقرأ الاتصال من متغير البيئة DATABASE_URL بدل كتابة كلمة المرور في الكود.

مثال من Model:

```prisma
model User {
  id           String   @id @default(cuid())
  email        String   @unique
  passwordHash String
  createdAt    DateTime @default(now())
}
```

- `model User`: تعريف جدول/كيان المستخدم.
- `@id`: المفتاح الأساسي.
- `@default(cuid())`: إنشاء ID افتراضي.
- `@unique`: يمنع تكرار البريد الإلكتروني.
- `@default(now())`: يسجل وقت الإنشاء تلقائيًا.

الـ Schema يحتوي كذلك على Models مثل Category وProduct وCartItem وOrder وOrderItem وAddress وغيرها، والعلاقات بينها موضحة باستخدام `@relation`.

**رحلة الـ migration في تطبيق Next.js:**
1. نعدّل Prisma schema.
2. نجهز Migration تمثل تغيير هيكل قاعدة البيانات.
3. في بيئة الإنتاج، `prisma migrate deploy` يطبق ملفات الـ migrations الموجودة.
4. Prisma Client يستخدم DATABASE_URL للوصول للبيانات.

**سؤال مناقشة:** الفرق بين Schema وMigration؟
**إجابة:** Schema بتوصف شكل البيانات والعلاقات المطلوبة، والـ Migration خطوات مسجلة لتطبيق تغييرات الشكل ده على قاعدة البيانات.

---

## 4) GitHub Actions — الفحص والنشر بشكل آلي

### الفكرة
Workflow هو ملف YAML بيقول لـ GitHub Actions: إمتى نشتغل؟ وعلى أي نظام؟ وإيه الخطوات اللي ننفذها؟

### Workflow النشر الحالي
الملف: `.github/workflows/deploy-nextjs.yml`

بداية الملف:

```yaml
name: Deploy Next.js Storefront to EC2
on:
  push:
    branches: [main]
    paths: ["nextjs-storefront/**", ".github/workflows/deploy-nextjs.yml"]
  workflow_dispatch:
permissions:
  contents: read
```

- `name`: اسم الـ Workflow في واجهة GitHub.
- `push`: تشغيل تلقائي عند Push على main بشرط إن التغيير يكون في مسارات Next.js المحددة.
- `workflow_dispatch`: يسمح بتشغيل يدوي من GitHub Actions.
- `permissions: contents: read`: أقل صلاحية لازمة لقراءة ملفات الريبو في هذا الـ Workflow.

### Job الفحص Verify

```yaml
verify:
  runs-on: ubuntu-latest
  defaults:
    run:
      working-directory: nextjs-storefront
  steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-node@v4
      with:
        node-version: 20
    - run: npm install --no-audit --no-fund
    - run: npm run prisma:generate:postgres
    - run: npm run lint
    - run: npm run typecheck
    - run: npm test
    - run: npm run build
```

- `runs-on`: بيحدد Runner مؤقت بنظام Ubuntu.
- `working-directory`: أوامر التشغيل هتتنفذ داخل مجلد Next.js.
- `checkout`: ينزّل نسخة من الكود للـ Runner.
- `setup-node`: يجهز Node.js 20.
- تثبيت الحزم، توليد Prisma Client، ثم lint وtypecheck والاختبارات والـ build.
- Job النشر لا يبدأ إلا بعد نجاح Verify بسبب `needs: verify`.

### Job النشر Deploy
الخطوة بتستخدم SSH Action للاتصال بسيرفر EC2 من خلال GitHub Secrets. السكريبت على السيرفر:
1. يجهز مجلد الريبو ويحدّثه من main.
2. يتأكد من وجود ملف البيئة الخاص بالإنتاج، ويتأكد من المتغيرات المطلوبة من غير ما يعرض قيم الأسرار.
3. يشغّل PostgreSQL ويبني صورة التطبيق.
4. يشغّل نسخة اختبار مؤقتة على 127.0.0.1:3000.
5. يختبر `/api/health` والصفحة الرئيسية.
6. لو الاختبار نجح، يوقف واجهة Nginx القديمة لو كانت شغالة، ويحوّل Next.js لمنفذ 80.
7. يعمل Health Checks بعد التحويل.
8. لو التحويل فشل، يحاول يرجّع تشغيل خدمات الواجهة القديمة ويحافظ على الـ volumes.

**مهم:** ده وصف للخطوات الموجودة في السكريبت. نجاح Workflow معين لازم يتأكد من سجل التشغيل نفسه؛ وجود YAML مش دليل إن كل Deploy نجح.

### Workflow القديم
- `.github/workflows/ci.yml`: فحوصات Django وAngular وبناء Docker images.
- `.github/workflows/deploy.yml`: نشر Django/Angular القديم يدويًا فقط حسب إعداداته الحالية.
- `.github/workflows/nextjs-ci.yml`: فحوصات إضافية لمسار Next.js حسب الـ triggers المكتوبة فيه.

**سؤال مناقشة:** ليه Verify قبل Deploy؟
**إجابة:** عشان ما ننشرش كود فشل في الفحص أو الاختبارات أو البناء.

---

## 5) Ansible — تجهيز السيرفر آليًا (مسار التطبيق القديم)

### الفكرة
Ansible أداة Configuration Management. بتنفذ Tasks على السيرفر عن طريق SSH، ومن غير Agent دائم على السيرفر.

**توضيح مهم:** الـ Playbook والـ Roles موجودين في الريبو، لكن نشر Next.js الحالي لا يستدعي Ansible.

### نقطة البداية
الملف: `ansible/playbooks/site.yml`

```yaml
- name: Configure NovaCart server and deploy the stack
  hosts: all
  become: true
  gather_facts: true
  roles:
    - common
    - docker
```

- `hosts: all`: نفّذ على الأجهزة الموجودة في Inventory.
- `become: true`: استخدم صلاحيات أعلى للمهام التي تحتاجها.
- `gather_facts: true`: اجمع معلومات عن نظام التشغيل والمعمارية وغيرها.
- `roles`: نفّذ دور common ثم docker.

بعد كده الـ Playbook:
- يتأكد إن مجلد المشروع موجود.
- يفحص إذا كان Git repository موجود.
- يعمل Clone أو Update للكود.
- يولّد ملف البيئة من Template ويضبط صلاحياته إلى 0600.
- يستدعي Deploy Role.

### دور common
الملف: `ansible/roles/common/tasks/main.yml`
- يحدث APT cache.
- يثبت أدوات أساسية مثل curl وgit وca-certificates وgnupg وunzip.
- استخدام `state: present` معناه إن Ansible يتأكد إن الحزمة موجودة؛ مش بيطلب تثبيت نسخة جديدة كل مرة بلا داعٍ.

### دور docker
الملف: `ansible/roles/docker/tasks/main.yml`
- يثبت المتطلبات.
- ينشئ مجلد مفاتيح APT.
- ينزّل مفتاح GPG الرسمي لـ Docker.
- يقرأ معمارية السيرفر.
- يضيف مستودع Docker الرسمي المناسب لتوزيعة Ubuntu.
- يثبت Docker Engine وCLI وcontainerd وBuildx وCompose plugin.
- يتأكد إن خدمة Docker بدأت ومفعلة عند إقلاع النظام.

### دور deploy
الملف: `ansible/roles/deploy/tasks/main.yml`
- يراجع ملف Compose باستخدام `config --quiet`.
- إما يسحب Images جاهزة، أو يبنيها من المصدر حسب المتغير `novacart_rebuild`.
- يشغّل الخدمات بـ `up -d`.
- ينتظر PostgreSQL باستخدام `pg_isready`.
- ينتظر Backend health endpoint.
- ينفذ إعدادات الصور والـ demo data لو الخيار مفعّل.
- ينتظر Frontend health endpoint.
- يعرض حالة الخدمات.

### مثال عملي: مهمة الصور
الملف: `ansible/roles/deploy/tasks/media.yml`

الفكرة هنا إننا:
1. ننشئ مجلد `/app/media/products` داخل backend container.
2. نضبط الملكية للمستخدم `app:app`.
3. نختبر هل كل صورة موجودة.
4. ننسخ الصور الناقصة فقط.
5. نشغّل seed script ونراجع علامة النتيجة.

### أوامر فحص آمنة قبل التنفيذ
من مجلد ansible وبعد تجهيز Inventory خاص وآمن:

```bash
ansible all -i inventories/aws/hosts.ini -m ping
ansible-playbook -i inventories/aws/hosts.ini playbooks/site.yml --syntax-check
ansible-playbook -i inventories/aws/hosts.ini playbooks/site.yml --check
```

- ping يتأكد من الوصول.
- syntax-check يراجع صياغة الـ Playbook.
- check يحاول عرض التغييرات المتوقعة من غير تطبيقها فعليًا، مع ملاحظة إن بعض Modules لا تدعم Check Mode بالكامل.

ما تشغّليش Playbook على Production لمجرد التجربة. راجع Inventory والمتغيرات وملف البيئة والـ Compose target الأول.

**سؤال مناقشة:** يعني إيه Idempotency في Ansible؟
**إجابة:** لما أشغّل نفس المهمة أكتر من مرة، المفروض توصل لنفس الحالة المطلوبة من غير ما تكرر تغييرات غير لازمة.

---

## 6) AWS EC2 وUbuntu وSSH — السيرفر والاتصال

### الفكرة
- EC2: ماكينة افتراضية في AWS.
- Ubuntu: نظام التشغيل على الماكينة.
- SSH: اتصال مشفر لإدارة السيرفر وتنفيذ الأوامر عن بُعد.

### إزاي النشر الحالي بيستخدم SSH؟
GitHub Actions بيقرأ عنوان السيرفر واسم المستخدم والمفتاح من Secrets، وبعدها ينفذ سكريبت النشر على EC2. المفتاح الخاص لا يتحط في Git ولا داخل الكود.

### أوامر فحص على السيرفر
```bash
uname -a
free -h
df -h
docker --version
docker compose version
docker ps
```
دي بتعرض معلومات النظام والذاكرة والمساحة وإصدارات Docker والحاويات الشغالة.

**سؤال مناقشة:** ليه SSH بدل فتح terminal على الويب؟
**إجابة:** SSH بيوفر قناة اتصال مشفرة ومناسبة للإدارة الآلية والبشرية، مع إمكانية تقييد الوصول بالمفاتيح وقواعد الشبكة.

---

## 7) Nginx — واجهة الويب في النظام القديم

الملفات: `frontend/Dockerfile` وملف إعداد Nginx داخل `frontend/`.

في الـ Legacy stack:
- Nginx يستقبل HTTP على port 80.
- يخدم ملفات Angular الثابتة.
- يمرر طلبات API إلى backend service.
- يخدم ملفات media من Volume مشترك.
- عنده endpoint اسمه `/healthz` للفحص.

**ما تخلطش بين المسارين:** في نشر Next.js الحالي، التطبيق نفسه مربوط على host port 80 بعد نجاح الاختبار؛ مش معنى وجود Nginx في ملفات المشروع إنه هو الواجهة الحالية بالضرورة.

**سؤال مناقشة:** إيه وظيفة Reverse Proxy؟
**إجابة:** يستقبل طلبات المستخدم ويوجهها للخدمة الداخلية المناسبة بدل ما المستخدم يتصل مباشرة بكل خدمة.

---

## 8) Docker Hub — مخزن صور Docker (المسار القديم)

Docker Hub هو Registry لتخزين ومشاركة Images.

في الـ Legacy deployment:
- GitHub Actions يبني صور backend وfrontend.
- ينشرها إلى Docker Hub.
- يستخدم Tag فيه commit SHA لتحديد النسخة بدقة، بالإضافة إلى `latest` كاسم متحرك لآخر نسخة.

أما Workflow Next.js الحالي فيبني الصورة على EC2 من الكود الموجود في الريبو؛ لا تفترض إنه بينشر Next.js image على Docker Hub.

---

## 9) Kubernetes وPrometheus/Grafana — إضافات اختيارية

- ملفات `infrastructure/k8s/` بتقدم أساسًا اختياريًا لتعريف موارد Kubernetes.
- مجلد `infrastructure/monitoring-demo/` فيه مثال/بيئة Monitoring اختيارية.

وجود الملفات لا يثبت إن Cluster أو Monitoring شغالين في الإنتاج. اشرحهم باعتبارهم Extensions موجودة في الريبو، إلا لو معاك دليل تشغيل فعلي.

---

## 10) خريطة سريعة: أفتح أنهي ملف؟

| لو هتشرح | افتح |
|---|---|
| بناء صورة Next.js | `nextjs-storefront/Dockerfile` |
| بناء Django Backend | `backend/Dockerfile` |
| بناء Angular + Nginx | `frontend/Dockerfile` |
| الخدمات الحالية | `nextjs-storefront/docker-compose.yml` |
| الخدمات القديمة | `infrastructure/docker-compose.yml` |
| شكل قاعدة البيانات الحالية | `nextjs-storefront/prisma/postgresql/schema.prisma` |
| نشر Next.js الحالي | `.github/workflows/deploy-nextjs.yml` |
| CI القديم | `.github/workflows/ci.yml` |
| Ansible orchestration | `ansible/playbooks/site.yml` |
| Ansible تجهيز النظام | `ansible/roles/common/tasks/main.yml` |
| Ansible تثبيت Docker | `ansible/roles/docker/tasks/main.yml` |
| Ansible نشر الخدمات | `ansible/roles/deploy/tasks/main.yml` |
| Ansible تجهيز الصور | `ansible/roles/deploy/tasks/media.yml` |

## 11) ملخص تحفظه للمناقشة في 20 ثانية

“بنستخدم Docker عشان نجهز التطبيق في Images قابلة للتشغيل، وDocker Compose عشان يشغّل التطبيق وقاعدة البيانات مع بعض ويربطهم بشبكة وVolumes. GitHub Actions بيعمل فحوصات وبناء، وبعد نجاحها بيتصل بسيرفر AWS EC2 عن طريق SSH وينفذ نشر Next.js باختبار داخلي قبل تحويل الترافيك للمنفذ العام. عندنا كمان Ansible لأتمتة تجهيز ونشر الـ Legacy Django/Angular stack، لكنه مش جزء من Workflow نشر Next.js الحالي.”

## 12) نصيحة أخيرة للفريق

وقت الشرح افتح الملف الحقيقي على GitHub، أشِر إلى الجزء اللي بتتكلم عنه، وبعدها اشرح **السبب والنتيجة**: كتبنا السطر ده ليه؟ وإيه اللي بيتغير لما يتنفذ؟ ده أقوى من حفظ تعريف الأداة لوحده.
