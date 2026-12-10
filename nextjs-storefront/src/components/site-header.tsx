"use client";
import Link from "next/link";
import {useState} from "react";
import {useTheme} from "next-themes";
import {useSession,signOut} from "next-auth/react";
import {Sun,Moon,Menu,X,UserRound,Package,Heart,LayoutDashboard,LogOut} from "lucide-react";
import {SearchBox} from "@/components/search-box";
import {CartDrawer} from "@/components/cart-drawer";
import {DirectionToggle} from "@/components/direction-toggle";
export function SiteHeader(){
 const[open,setOpen]=useState(false);
 const{theme,setTheme}=useTheme();
 const{data:session}=useSession();
 const isAdmin=session?.user?.role==="ADMIN";
 const closeMenu=()=>setOpen(false);
 return <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur dark:border-slate-800 dark:bg-slate-950/95">
  <div className="container-page flex h-16 items-center gap-3">
   <button aria-label={open?"Close menu":"Open menu"} aria-expanded={open} className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800 md:hidden" onClick={()=>setOpen(!open)}>{open?<X/>:<Menu/>}</button>
   <Link href="/" onClick={closeMenu} className="shrink-0 text-2xl font-black tracking-tight text-blue-600">nova<span className="text-slate-900 dark:text-white">cart.</span></Link>
   <div className="hidden min-w-0 flex-1 md:block"><SearchBox/></div>
   <nav aria-label="Main navigation" className="ml-auto hidden items-center gap-4 text-sm font-semibold lg:flex">
    <Link href="/products">Shop</Link><Link href="/wishlist">Wishlist</Link><Link href="/orders">Orders</Link><Link href="/profile">Profile</Link>{isAdmin&&<Link href="/admin" className="text-blue-600">Admin</Link>}
   </nav>
   <CartDrawer/>
   <DirectionToggle/>
   <button aria-label="Toggle dark mode" onClick={()=>setTheme(theme==="dark"?"light":"dark")} className="rounded-xl p-2 hover:bg-slate-100 dark:hover:bg-slate-800">{theme==="dark"?<Sun size={19}/>:<Moon size={19}/>}</button>
   {session?.user?<button onClick={()=>signOut({callbackUrl:"/"})} className="hidden rounded-xl bg-slate-900 px-4 py-2 text-sm font-bold text-white sm:block dark:bg-white dark:text-slate-900">Sign out</button>:<Link href="/sign-in" className="hidden rounded-xl bg-blue-600 px-4 py-2 text-sm font-bold text-white sm:block">Sign in</Link>}
  </div>
  <div className="container-page pb-3 md:hidden"><SearchBox/></div>
  {open&&<nav aria-label="Mobile navigation" className="container-page flex flex-col gap-1 border-t border-slate-100 pb-4 pt-3 text-sm font-semibold dark:border-slate-800 md:hidden">
   <Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 hover:bg-slate-100 dark:hover:bg-slate-800" href="/products">Shop</Link>
   <Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 hover:bg-slate-100 dark:hover:bg-slate-800" href="/wishlist"><Heart size={17}/>Wishlist</Link>
   <Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 hover:bg-slate-100 dark:hover:bg-slate-800" href="/orders"><Package size={17}/>Orders</Link>
   {session?.user?<><Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 hover:bg-slate-100 dark:hover:bg-slate-800" href="/profile"><UserRound size={17}/>My profile</Link>{isAdmin&&<Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 text-blue-600 hover:bg-slate-100 dark:hover:bg-slate-800" href="/admin"><LayoutDashboard size={17}/>Admin dashboard</Link>}<button onClick={()=>{closeMenu();signOut({callbackUrl:"/"});}} className="flex items-center gap-3 rounded-lg px-3 py-3 text-left text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800"><LogOut size={17}/>Sign out</button></>:<Link onClick={closeMenu} className="flex items-center gap-3 rounded-lg px-3 py-3 text-blue-600 hover:bg-slate-100 dark:hover:bg-slate-800" href="/sign-in"><UserRound size={17}/>Sign in</Link>}
  </nav>}
 </header>;
}