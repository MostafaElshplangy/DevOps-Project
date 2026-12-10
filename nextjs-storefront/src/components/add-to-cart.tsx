"use client";
import { useState } from "react";
import { ShoppingCart, Check } from "lucide-react";
type Variant = { name: string; values: string[] };
export function AddToCart({ productId, disabled = false, variants = [] }: { productId: string; disabled?: boolean; variants?: Variant[] }) {
  const [selected, setSelected] = useState<Record<string,string>>(() => Object.fromEntries(variants.map(v => [v.name, v.values[0] ?? ""])));
  const [busy,setBusy]=useState(false),[done,setDone]=useState(false),[error,setError]=useState("");
  async function add() {
    setBusy(true); setError("");
    try { const response=await fetch("/api/cart",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({productId,quantity:1,selectedOptions:selected})}); const data=await response.json(); if(!response.ok) throw new Error(data.error||"Could not add this item"); setDone(true); window.setTimeout(()=>setDone(false),1500); }
    catch(e){setError(e instanceof Error?e.message:"Could not add item.");} finally{setBusy(false);}
  }
  return <div className="space-y-3">
    {variants.map(v=><label key={v.name} className="block text-sm font-semibold">{v.name}<select value={selected[v.name]??""} onChange={e=>setSelected(current=>({...current,[v.name]:e.target.value}))} className="mt-1 w-full rounded-xl border px-3 py-3 dark:border-slate-700 dark:bg-slate-800">{v.values.map(value=><option key={value} value={value}>{value}</option>)}</select></label>)}
    <button disabled={disabled||busy} onClick={add} className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-6 py-4 font-bold text-white transition hover:bg-blue-700 disabled:opacity-50">{done?<Check/>:<ShoppingCart/>}{busy?"Adding...":done?"Added to cart":"Add to cart"}</button>
    {error&&<p role="alert" className="text-sm text-rose-600">{error} <a href="/sign-in" className="underline">Sign in</a></p>}
  </div>;
}