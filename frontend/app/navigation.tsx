"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Dumbbell, History, LayoutDashboard, LibraryBig } from "lucide-react";

const destinations = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/routines", label: "Routines", icon: LibraryBig },
  { href: "/history", label: "History", icon: History },
];

export default function Navigation() {
  // Use the URL so the active tab also follows the browser's Back button.
  const path = usePathname();
  return (
    <header className="border-b border-line bg-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-2 px-4 sm:px-8">
        <Link href="/" className="flex items-center gap-2 py-4 text-lg font-extrabold tracking-tight sm:text-xl">
          <span className="rounded-xl bg-accent p-2 text-white"><Dumbbell strokeWidth={2.5} /></span>
          Gym Tracker
        </Link>
        <nav aria-label="Main" className="order-last flex w-full justify-between gap-2 md:order-none md:w-auto md:gap-8">
          {destinations.map(({ href, label, icon: Icon }) => (
            <Link key={href} href={href} aria-current={path === href || path.startsWith(href + "/") ? "page" : undefined}
              className="flex items-center gap-1.5 border-b-[3px] border-transparent py-3 text-xs font-bold text-muted hover:text-accent aria-[current]:border-accent aria-[current]:text-accent sm:text-sm md:py-6">
              <Icon size={17} />{label}
            </Link>
          ))}
        </nav>
        <span className="flex items-center gap-2 rounded-full bg-ice px-3 py-1.5 text-xs font-bold text-accent">
          <span className="size-2 rounded-full bg-accent" />Sample data
        </span>
      </div>
    </header>
  );
}
