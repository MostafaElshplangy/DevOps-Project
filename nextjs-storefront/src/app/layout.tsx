import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/providers";
import { SiteHeader } from "@/components/site-header";
const inter=Inter({subsets:["latin"]});
export const metadata:Metadata={title:"NovaCart | Shop smarter",description:"A modern demonstration shopping experience."};
export default function RootLayout({children}:{children:React.ReactNode}) {
 return <html lang="en" suppressHydrationWarning><body className={inter.className}><Providers><SiteHeader/>{children}<footer className="mt-20 border-t border-slate-200 py-10 text-center text-sm text-slate-500 dark:border-slate-800">NovaCart demo store · No real payments are processed.</footer></Providers></body></html>;
}