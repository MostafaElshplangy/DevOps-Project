import { NextResponse } from "next/server";
import { z } from "zod";
import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
import { addressSchema } from "@/lib/validators";
const updateSchema = addressSchema.partial().extend({ label: z.string().trim().min(1).max(40).optional(), isDefault: z.boolean().optional() });
export async function PATCH(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const { id } = await params; const parsed = updateSchema.safeParse(await req.json().catch(() => null));
  if (!parsed.success || !Object.keys(parsed.data ?? {}).length) return NextResponse.json({ error: "Invalid address details." }, { status: 400 });
  const current = await prisma.address.findFirst({ where: { id, userId: session.user.id } }); if (!current) return NextResponse.json({ error: "Address not found." }, { status: 404 });
  const { isDefault, ...data } = parsed.data;
  const updated = await prisma.$transaction(async tx => {
    if (isDefault) await tx.address.updateMany({ where: { userId: session.user.id }, data: { isDefault: false } });
    return tx.address.update({ where: { id }, data: { ...data, ...(isDefault === undefined ? {} : { isDefault }) } });
  });
  return NextResponse.json({ address: updated });
}
export async function DELETE(_req: Request, { params }: { params: Promise<{ id: string }> }) {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const { id } = await params; const address = await prisma.address.findFirst({ where: { id, userId: session.user.id } });
  if (!address) return NextResponse.json({ error: "Address not found." }, { status: 404 });
  await prisma.$transaction(async tx => {
    await tx.address.delete({ where: { id } });
    if (address.isDefault) { const next = await tx.address.findFirst({ where: { userId: session.user.id }, orderBy: { createdAt: "desc" } }); if (next) await tx.address.update({ where: { id: next.id }, data: { isDefault: true } }); }
  });
  return NextResponse.json({ ok: true });
}