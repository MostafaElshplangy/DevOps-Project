"use client";
import { useEffect, useState } from "react";

const STORAGE_KEY = "novacart-direction";

export function DirectionToggle() {
  const [rtl, setRtl] = useState(false);

  useEffect(() => {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    const nextRtl = saved === "rtl";
    setRtl(nextRtl);
    document.documentElement.dir = nextRtl ? "rtl" : "ltr";
    // Direction is a layout preference, not a language switch. Keep the
    // document language English until translated copy is actually available.
    document.documentElement.lang = "en";
  }, []);

  function toggle() {
    const nextRtl = !rtl;
    setRtl(nextRtl);
    document.documentElement.dir = nextRtl ? "rtl" : "ltr";
    document.documentElement.lang = "en";
    window.localStorage.setItem(STORAGE_KEY, nextRtl ? "rtl" : "ltr");
  }

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label="Toggle layout direction"
      aria-pressed={rtl}
      title="Changes text direction only; it does not translate the interface"
      className="rounded-xl border px-2 py-2 text-xs font-bold"
    >
      {rtl ? "RTL" : "LTR"}
    </button>
  );
}
