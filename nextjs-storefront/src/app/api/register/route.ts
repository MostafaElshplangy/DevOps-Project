import { NextResponse } from "next/server";
import { hash } from "bcryptjs";
import { prisma } from "@/lib/prisma";
import { registerSchema } from "@/lib/validators";
export async function POST(request:Request) {
 const body=await request.json().catch(()=>null); const parsed=registerSchema.safeParse(body);
 if(!parsed.success)return NextResponse.json({error:"Please check your details."},{status:400});
 const email=parsed.data.email.toLowerCase();
 if(await prisma.user.findUnique({where:{email}}))return NextResponse.json({error:"Email is already registered."},{status:409});
 const user=await prisma.user.create({data:{name:parsed.data.name,email,passwordHash:await hash(parsed.data.password,12)},select:{id:true,name:true,email:true}});
 return NextResponse.json({user},{status:201});
}