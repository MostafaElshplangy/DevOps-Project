import {prisma} from "@/lib/prisma";import {AdminTaxonomyManager} from "@/components/admin-taxonomy-manager";
export const dynamic="force-dynamic";
export default async function AdminBrands(){const rows=await prisma.brand.findMany({include:{_count:{select:{products:true}}},orderBy:{name:"asc"}});return <AdminTaxonomyManager kind="brands" rows={rows}/>}