# NovaCart Next.js Storefront

Demo e-commerce project built with Next.js App Router, TypeScript, Tailwind CSS, Framer Motion, Prisma, NextAuth Credentials, bcrypt, Zod and Recharts.

## Local run (Node.js 20+, SQLite)
```bash
cd nextjs-storefront
cp .env.example .env
npm install
npm run prisma:generate:sqlite
npm run prisma:migrate:dev -- --name init
npm run seed
npm run dev
```
Open http://localhost:3000. Demo admin credentials: `admin@demo.com` / `Admin123!`. Change the password before exposing the app.

## PostgreSQL production commands
Set the production `DATABASE_URL` and run:
```bash
npm run prisma:generate:postgres
npm run prisma:migrate:deploy
npm run seed
npm run build
npm start
```
Separate schema and migration folders are maintained because SQLite and PostgreSQL use different Prisma datasource providers.

## Checks
```bash
npm run lint
npm run typecheck
npm test
```

The seed creates 24 sample products, 6 categories, 12 brands and one admin account. Product image URLs are demo imagery and should be replaced with owned/licensed assets for public use. Orders are demo records only: no payment gateway, card data, real charge or inventory decrement.