import {prisma} from "@/lib/prisma";import {AdminTaxonomyManager} from "@/components/admin-taxonomy-manager";
export const dynamic="force-dynamic";
export default async function AdminCategories(){const rows=await prisma.category.findMany({include:{_count:{select:{products:true}}},orderBy:{name:"asc"}});return <AdminTaxonomyManager kind="categories" rows={rows}/>}