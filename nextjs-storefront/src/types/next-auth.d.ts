import type { DefaultSession } from "next-auth";
import "next-auth";
declare module "next-auth" {
  interface User { role?: string }
  interface Session { user: { id: string; role: string } & NonNullable<DefaultSession["user"]> }
}
declare module "next-auth/jwt" { interface JWT { id?: string; role?: string } }