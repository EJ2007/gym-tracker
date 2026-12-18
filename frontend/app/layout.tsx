import type { Metadata } from "next";
import "@fontsource-variable/manrope";
import "./globals.css";
import Navigation from "./navigation";

export const metadata: Metadata = {
  title: "Gym Tracker",
  description: "Explore a sample training week and try a Push Day routine.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Navigation />
        <main className="mx-auto max-w-6xl px-4 py-6 sm:px-8 sm:py-10">
          {children}
        </main>
      </body>
    </html>
  );
}
