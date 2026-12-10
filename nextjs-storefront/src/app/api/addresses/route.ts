import { NextResponse } from "next/server";
import { z } from "zod";
import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
import { addressSchema } from "@/lib/validators";
const createSchema = addressSchema.extend({ label: z.string().trim().min(1).max(40).default("Home") });
export async function GET() {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  return NextResponse.json({ addresses: await prisma.address.findMany({ where: { userId: session.user.id }, orderBy: [{ isDefault: "desc" }, { createdAt: "desc" }] }) });
}
export async function POST(req: Request) {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const parsed = createSchema.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ error: "Please check the address details." }, { status: 400 });
  const { label, ...address } = parsed.data; const count = await prisma.address.count({ where: { userId: session.user.id } });
  const created = await prisma.$transaction(async tx => {
    return tx.address.create({ data: { ...address, label, isDefault: count === 0, userId: session.user.id } });
  });
  return NextResponse.json({ address: created }, { status: 201 });
}