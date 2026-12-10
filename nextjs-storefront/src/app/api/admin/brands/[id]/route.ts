import { NextResponse } from "next/server";
import { z } from "zod";
import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
const schema = z.object({ name: z.string().trim().min(2).max(80).optional(), slug: z.string().min(2).max(90).regex(/^[a-z0-9-]+$/).optional() }).refine(v => Object.keys(v).length > 0);
export async function PATCH(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const session = await auth(); if (session?.user?.role !== "ADMIN") return NextResponse.json({ error: "Forbidden" }, { status: 403 });
  const { id } = await params; const parsed = schema.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ error: "Invalid brand data." }, { status: 400 });
  try { return NextResponse.json({ brand: await prisma.brand.update({ where: { id }, data: parsed.data }) }); }
  catch { return NextResponse.json({ error: "Brand not found or name/slug already exists." }, { status: 409 }); }
}
export async function DELETE(_req: Request, { params }: { params: Promise<{ id: string }> }) {
  const session = await auth(); if (session?.user?.role !== "ADMIN") return NextResponse.json({ error: "Forbidden" }, { status: 403 });
  const { id } = await params; const brand = await prisma.brand.findUnique({ where: { id }, include: { _count: { select: { products: true } } } });
  if (!brand) return NextResponse.json({ error: "Brand not found." }, { status: 404 });
  if (brand._count.products) return NextResponse.json({ error: "This brand still has products. Reassign those products first." }, { status: 409 });
  await prisma.brand.delete({ where: { id } }); return NextResponse.json({ ok: true });
}