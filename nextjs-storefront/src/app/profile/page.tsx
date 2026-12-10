import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
import { redirect } from "next/navigation";
import { AddressManager } from "@/components/address-manager";
export const dynamic = "force-dynamic";
export default async function ProfilePage() {
  const session = await auth(); if (!session?.user?.id) redirect("/sign-in");
  const [user, addresses] = await Promise.all([
    prisma.user.findUnique({ where: { id: session.user.id }, select: { name: true, email: true, createdAt: true } }),
    prisma.address.findMany({ where: { userId: session.user.id }, orderBy: [{ isDefault: "desc" }, { createdAt: "desc" }] })
  ]);
  return <main className="container-page py-12"><h1 className="text-3xl font-black">My profile</h1>
    <div className="card mt-6 p-6"><p><b>Name:</b> {user?.name}</p><p className="mt-2"><b>Email:</b> {user?.email}</p><p className="mt-2 text-sm text-slate-500">Member since {user?.createdAt.toLocaleDateString()}</p></div>
    <h2 className="mt-10 text-2xl font-black">Saved addresses</h2><AddressManager addresses={addresses} />
  </main>;
}