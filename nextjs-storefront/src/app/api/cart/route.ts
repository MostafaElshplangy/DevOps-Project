import { NextResponse } from "next/server";
import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
import { z } from "zod";
const schema = z.object({ productId: z.string().min(1), quantity: z.number().int().min(1).max(20).default(1), selectedOptions: z.record(z.string(), z.string()).default({}) });
export async function GET() {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Sign in to view your cart." }, { status: 401 });
  const items = await prisma.cartItem.findMany({ where: { userId: session.user.id }, include: { product: { include: { images: true, brand: true } } } });
  return NextResponse.json({ items });
}
export async function POST(req: Request) {
  const session = await auth(); if (!session?.user?.id) return NextResponse.json({ error: "Sign in to add items to your cart." }, { status: 401 });
  const parsed = schema.safeParse(await req.json().catch(() => null)); if (!parsed.success) return NextResponse.json({ error: "Invalid cart item." }, { status: 400 });
  const input = parsed.data, product = await prisma.product.findFirst({ where: { id: input.productId, active: true } });
  if (!product || product.stock < input.quantity) return NextResponse.json({ error: "Item unavailable or stock insufficient." }, { status: 409 });
  let allowed: { name: string; values: string[] }[] = [];
  try { allowed = JSON.parse(product.variantsJson || "[]"); } catch { allowed = []; }
  for (const option of allowed) if (!option.values.includes(input.selectedOptions[option.name])) return NextResponse.json({ error: `Please select a valid option for ${option.name}.` }, { status: 400 });
  if (Object.keys(input.selectedOptions).length !== allowed.length || Object.keys(input.selectedOptions).some(key => !allowed.some(option => option.name === key))) return NextResponse.json({ error: "Please select all available product options." }, { status: 400 });
  const optionsJson = JSON.stringify(input.selectedOptions);
  const existing = await prisma.cartItem.findFirst({ where: { userId: session.user.id, productId: product.id, selectedOptionsJson: optionsJson } });
  const nextQuantity = (existing?.quantity ?? 0) + input.quantity;
  const totalInCart = await prisma.cartItem.aggregate({ where: { userId: session.user.id, productId: product.id }, _sum: { quantity: true } });
  if ((totalInCart._sum.quantity ?? 0) + input.quantity > product.stock) return NextResponse.json({ error: "Cart quantity exceeds available stock." }, { status: 409 });
  const item = await prisma.cartItem.upsert({
    where: { userId_productId_selectedOptionsJson: { userId: session.user.id, productId: product.id, selectedOptionsJson: optionsJson } },
    create: { userId: session.user.id, productId: product.id, quantity: input.quantity, selectedOptionsJson: optionsJson },
    update: { quantity: nextQuantity }
  });
  return NextResponse.json({ item }, { status: 201 });
}