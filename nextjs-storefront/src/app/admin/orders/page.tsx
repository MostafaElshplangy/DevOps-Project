import {prisma} from "@/lib/prisma";import {AdminOrdersManager} from "@/components/admin-orders-manager";
export const dynamic="force-dynamic";
export default async function AdminOrders(){const orders=await prisma.order.findMany({include:{user:true,items:true},orderBy:{createdAt:"desc"},take:100});return <AdminOrdersManager orders={orders.map(o=>({...o,createdAt:o.createdAt.toISOString()}))}/>}