import {NextResponse} from "next/server";
import {auth} from "@/auth";
import {prisma} from "@/lib/prisma";
import {z} from "zod";
const schema=z.object({quantity:z.number().int().min(1).max(20)});
export async function PATCH(req:Request,{params}:{params:Promise<{itemId:string}>}){const s=await auth();if(!s?.user?.id)return NextResponse.json({error:"Unauthorized"},{status:401});const{itemId}=await params;const p=schema.safeParse(await req.json().catch(()=>null));if(!p.success)return NextResponse.json({error:"Invalid quantity"},{status:400});const item=await prisma.cartItem.findFirst({where:{id:itemId,userId:s.user.id},include:{product:true}});if(!item)return NextResponse.json({error:"Item not found"},{status:404});const totals=await prisma.cartItem.aggregate({where:{userId:s.user.id,productId:item.productId,id:{not:itemId}},_sum:{quantity:true}});
if((totals._sum.quantity??0)+p.data.quantity>item.product.stock)return NextResponse.json({error:"Cart quantity exceeds available stock."},{status:409});
await prisma.cartItem.update({where:{id:itemId},data:{quantity:p.data.quantity}});return NextResponse.json({ok:true});}
export async function DELETE(_req:Request,{params}:{params:Promise<{itemId:string}>}){const s=await auth();if(!s?.user?.id)return NextResponse.json({error:"Unauthorized"},{status:401});const{itemId}=await params;await prisma.cartItem.deleteMany({where:{id:itemId,userId:s.user.id}});return NextResponse.json({ok:true});}