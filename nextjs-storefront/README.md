# NovaCart Next.js Storefront

A demo e-commerce application using Next.js App Router, TypeScript, Tailwind CSS, Framer Motion, Prisma, NextAuth Credentials, bcrypt, Zod and Recharts.

## Local setup (Node 20+, SQLite)
```bash
cd nextjs-storefront
cp .env.example .env
npm install
npm run prisma:generate:sqlite
npx prisma migrate dev --schema prisma/schema.sqlite.prisma --name init
npm run seed
npm run dev
```
Open http://localhost:3000. Demo admin: `admin@demo.com` / `Admin123!`. Change this password before exposing the application.

## Production (PostgreSQL)
Set `DATABASE_URL` to your PostgreSQL connection string, then run:
```bash
npm run prisma:generate:postgres
npm run prisma:migrate:deploy
npm run seed
npm run build
npm start
```
Two Prisma schema files are maintained in parallel because Prisma's datasource provider is a schema-level choice: SQLite for local development, PostgreSQL for production. Keep them synchronized when changing models.

## Quality commands
```bash
npm run lint
npm run typecheck
npm test
```

Product images in the demo seed use placeholder/remote image URLs. Replace with owned or licensed assets before public launch. All checkout orders are demonstration records only: no gateway, card details, payment, charge or inventory decrement.