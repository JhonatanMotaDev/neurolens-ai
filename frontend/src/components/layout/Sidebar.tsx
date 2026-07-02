"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

const nav = [
  { href: "/", label: "Dashboard" },
  { href: "/upload", label: "Upload EEG" },
  { href: "/datasets", label: "Datasets" },
  { href: "/training", label: "Training" },
  { href: "/predictions", label: "Predictions" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex w-64 flex-col border-r border-white/5 bg-[#0a0a0a] p-6">
      <div className="mb-10">
        <h1 className="text-xl font-bold tracking-tight text-neuro-500">NeuroLens</h1>
        <p className="mt-1 text-xs text-slate-400">EEG Analysis MVP</p>
      </div>
      <nav className="flex flex-col gap-1">
        {nav.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={clsx(
              "rounded-lg px-3 py-2 text-sm font-medium transition",
              pathname === item.href
                ? "bg-white/10 text-white"
                : "text-slate-400 hover:bg-white/5 hover:text-slate-200"
            )}
          >
            {item.label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
