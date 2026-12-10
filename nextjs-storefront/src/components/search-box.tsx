"use client";
import Link from "next/link";
import {useEffect,useState} from "react";
import {Search} from "lucide-react";
type Result={id:string;name:string;slug:string;priceCents:number};
export function SearchBox(){
 const[q,setQ]=useState(""),[items,setItems]=useState<Result[]>([]),[open,setOpen]=useState(false);
 useEffect(()=>{
  if(q.trim().length<2){setItems([]);return;}
  const controller=new AbortController();
  const timer=setTimeout(async()=>{
   try{
    const r=await fetch(`/api/search?q=${encodeURIComponent(q)}`,{signal:controller.signal});
    if(r.ok){const d=await r.json();setItems(d.products??[]);setOpen(true);}
   }catch(error){if(error instanceof Error&&error.name!=="AbortError")setItems([]);}
  },250);
  return()=>{clearTimeout(timer);controller.abort();};
 },[q]);
 return <div className="relative w-full md:flex-1">
  <form action="/products" className="flex w-full overflow-hidden rounded-xl border border-slate-200 bg-slate-50 dark:border-slate-700 dark:bg-slate-900">
   <input name="q" autoComplete="off" value={q} onFocus={()=>setOpen(true)} onChange={e=>setQ(e.target.value)} placeholder="Search products, brands and more..." aria-label="Search products" className="w-full min-w-0 bg-transparent px-4 py-2 outline-none"/>
   <button aria-label="Search" className="bg-blue-600 px-4 text-white"><Search size={18}/></button>
  </form>
  {open&&items.length>0&&<div className="absolute left-0 right-0 top-full z-50 mt-2 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl dark:border-slate-700 dark:bg-slate-900">
   {items.map(p=><Link key={p.id} href={`/products/${p.slug}`} onClick={()=>{setOpen(false);setQ(p.name);}} className="flex items-center justify-between gap-3 border-b p-3 text-sm last:border-0 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800"><span className="font-semibold">{p.name}</span><span className="whitespace-nowrap text-blue-600">{(p.priceCents/100).toFixed(0)} EGP</span></Link>)}
  </div>}
  {open&&<button aria-label="Close suggestions" className="fixed inset-0 -z-10 cursor-default" onClick={()=>setOpen(false)}/>}
 </div>;
}