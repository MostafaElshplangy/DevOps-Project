import Link from "next/link";
import {prisma} from "@/lib/prisma";
import {ProductCard} from "@/components/product-card";
import {ArrowRight,Sparkles,Truck,ShieldCheck,Headphones,Smartphone,Laptop,House,Gamepad2,Plug,Zap} from "lucide-react";
import type {LucideIcon} from "lucide-react";
export const dynamic="force-dynamic";
const categoryIcons:Record<string,LucideIcon>={
 electronics:Smartphone,
 computers:Laptop,
 "home-kitchen":House,
 audio:Headphones,
 accessories:Plug,
 gaming:Gamepad2
};
export default async function HomePage(){
 const[featured,categories,deals]=await Promise.all([
  prisma.product.findMany({where:{active:true,featured:true},include:{images:{orderBy:{sortOrder:"asc"}},brand:true,category:true},take:8}),
  prisma.category.findMany({include:{_count:{select:{products:true}}},take:6}),
  prisma.product.findMany({where:{active:true,compareAtCents:{not:null}},include:{images:true,brand:true,category:true},take:4})
 ]);
 return <main>
  <section className="container-page py-6 sm:py-10">
   <div className="relative overflow-hidden rounded-[2rem] bg-gradient-to-br from-slate-950 via-blue-950 to-blue-700 px-6 py-12 text-white sm:px-12 sm:py-20">
    <div className="relative z-10 max-w-2xl">
     <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1 text-xs font-bold"><Sparkles size={14}/> THE SMARTER WAY TO SHOP</span>
     <h1 className="mt-5 text-4xl font-black leading-tight sm:text-6xl">Good finds.<br/><span className="text-blue-200">Better everyday.</span></h1>
     <p className="mt-5 max-w-lg text-sm leading-7 text-blue-100 sm:text-base">Discover useful tech, home essentials and everyday favorites — all in one easy place.</p>
     <Link href="/products" className="mt-8 inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 font-bold text-slate-950 transition hover:bg-blue-100">Explore products <ArrowRight size={18}/></Link>
    </div>
    <div aria-hidden="true" className="pointer-events-none absolute -right-16 -top-20 h-80 w-80 rounded-full border-[40px] border-white/10"/>
    <div aria-hidden="true" className="pointer-events-none absolute -bottom-36 right-24 h-72 w-72 rounded-full bg-cyan-400/20 blur-3xl"/>
   </div>
  </section>
  <section className="container-page py-5">
   <div className="mb-5 flex items-end justify-between gap-3"><div><p className="text-sm font-bold uppercase tracking-widest text-blue-600">Browse by interest</p><h2 className="mt-1 text-2xl font-black">Shop categories</h2></div><Link href="/products" className="shrink-0 text-sm font-bold text-blue-600">View all <span aria-hidden="true">→</span></Link></div>
   <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
    {categories.map(c=>{const Icon=categoryIcons[c.slug]??Zap;return <Link key={c.id} href={`/products?category=${c.slug}`} className="group rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition duration-200 hover:-translate-y-1 hover:border-blue-300 hover:shadow-md dark:border-slate-800 dark:bg-slate-900 sm:p-5">
     <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-600 transition group-hover:bg-blue-600 group-hover:text-white dark:bg-slate-800"><Icon size={23}/></div>
     <h3 className="font-bold leading-snug">{c.name}</h3><p className="mt-1 text-xs text-slate-500">{c._count.products} products</p>
    </Link>;})}
   </div>
  </section>
  <section className="container-page py-10">
   <div className="mb-5 flex items-end justify-between gap-3"><div><p className="text-sm font-bold uppercase tracking-widest text-blue-600">Picked for you</p><h2 className="mt-1 text-2xl font-black">Featured products</h2></div><Link href="/products" className="shrink-0 text-sm font-bold text-blue-600">Shop all <span aria-hidden="true">→</span></Link></div>
   {featured.length?<div className="grid grid-cols-2 gap-4 md:grid-cols-4">{featured.map(p=><ProductCard key={p.id} product={p}/>)}</div>:<div className="card p-8 text-center text-slate-500">Featured products will appear here soon.</div>}
  </section>
  {deals.length>0&&<section className="container-page py-8">
   <div className="mb-5"><p className="text-sm font-bold uppercase tracking-widest text-blue-600">Worth a look</p><h2 className="mt-1 text-2xl font-black">Special picks</h2></div>
   <div className="grid grid-cols-2 gap-4 md:grid-cols-4">{deals.map(p=><ProductCard key={p.id} product={p}/>)}</div>
  </section>}
  <section className="container-page grid gap-4 py-10 sm:grid-cols-3">
   <div className="card flex items-center gap-4 p-5"><Truck className="shrink-0 text-blue-600"/><div><b>Easy delivery</b><p className="text-xs text-slate-500">Clear delivery details</p></div></div>
   <div className="card flex items-center gap-4 p-5"><ShieldCheck className="shrink-0 text-blue-600"/><div><b>Demo-safe checkout</b><p className="text-xs text-slate-500">No real payments processed</p></div></div>
   <div className="card flex items-center gap-4 p-5"><Headphones className="shrink-0 text-blue-600"/><div><b>Here to help</b><p className="text-xs text-slate-500">A simple shopping experience</p></div></div>
  </section>
 </main>;
}