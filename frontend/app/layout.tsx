import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "OneBank — Simpler Banking Assistance",
  description: "A demo platform for organizing banking assistance requests."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
