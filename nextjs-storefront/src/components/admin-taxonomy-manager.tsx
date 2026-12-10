"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
type Row = { id: string; name: string; slug: string; _count: { products: number } };
export function AdminTaxonomyManager({ kind, rows }: { kind: "categories" | "brands"; rows: Row[] }) {
  const [name, setName] = useState(""), [slug, setSlug] = useState(""), [editing, setEditing] = useState<string | null>(null);
  const [error, setError] = useState(""), [busy, setBusy] = useState(false), router = useRouter();
  const label = kind === "brands" ? "Brand" : "Category";
  function makeSlug(value: string) { return value.toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
  function startEdit(row: Row) { setEditing(row.id); setName(row.name); setSlug(row.slug); setError(""); }
  function reset() { setEditing(null); setName(""); setSlug(""); setError(""); }
  async function submit(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setError("");
    try {
      const response = await fetch(editing ? `/api/admin/${kind}/${editing}` : `/api/admin/${kind}`, {
        method: editing ? "PATCH" : "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim(), slug: (slug.trim() || makeSlug(name)) })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not save.");
      reset(); router.refresh();
    } catch (err) { setError(err instanceof Error ? err.message : "Could not save."); }
    finally { setBusy(false); }
  }
  async function remove(row: Row) {
    if (!window.confirm(`Delete "${row.name}"?`)) return;
    setBusy(true); setError("");
    try {
      const response = await fetch(`/api/admin/${kind}/${row.id}`, { method: "DELETE" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not delete.");
      if (editing === row.id) reset(); router.refresh();
    } catch (err) { setError(err instanceof Error ? err.message : "Could not delete."); }
    finally { setBusy(false); }
  }
  return <div>
    <form onSubmit={submit} className="card mb-6 flex flex-wrap gap-3 p-5">
      <div className="grid min-w-0 flex-1 gap-2 sm:grid-cols-2">
        <input required minLength={2} maxLength={80} value={name} onChange={e => { setName(e.target.value); if (!editing) setSlug(makeSlug(e.target.value)); }} placeholder={`${label} name`} className="min-w-0 rounded-xl border px-3 py-2 dark:border-slate-700 dark:bg-slate-800" />
        <input required minLength={2} pattern="[a-z0-9-]+" value={slug} onChange={e => setSlug(e.target.value)} placeholder="url-friendly-slug" className="min-w-0 rounded-xl border px-3 py-2 dark:border-slate-700 dark:bg-slate-800" />
      </div>
      <button disabled={busy} className="rounded-xl bg-blue-600 px-5 py-2 font-bold text-white">{busy ? "Saving..." : editing ? "Save changes" : "Add"}</button>
      {editing && <button type="button" onClick={reset} className="rounded-xl border px-4 py-2">Cancel</button>}
      {error && <p role="alert" className="w-full text-sm text-rose-600">{error}</p>}
    </form>
    <div className="card overflow-x-auto"><table className="w-full text-left text-sm">
      <thead className="bg-slate-100 dark:bg-slate-800"><tr><th className="p-4">Name</th><th className="p-4">Slug</th><th className="p-4">Products</th><th className="p-4">Actions</th></tr></thead>
      <tbody>{rows.map(row => <tr key={row.id} className="border-t dark:border-slate-800">
        <td className="p-4 font-bold">{row.name}</td><td className="p-4">{row.slug}</td><td className="p-4">{row._count.products}</td>
        <td className="flex gap-2 p-4"><button onClick={() => startEdit(row)} className="rounded-lg border px-3 py-1.5">Edit</button><button disabled={busy || row._count.products > 0} title={row._count.products ? "Move or remove linked products first" : "Delete"} onClick={() => remove(row)} className="rounded-lg border border-rose-200 px-3 py-1.5 text-rose-600 disabled:opacity-40">Delete</button></td>
      </tr>)}</tbody>
    </table>{rows.length === 0 && <p className="p-6 text-center text-slate-500">No {kind} yet.</p>}</div>
  </div>;
}