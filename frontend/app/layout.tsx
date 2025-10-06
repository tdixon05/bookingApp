import type { Metadata } from "next";
import "../styles/globals.css";

export const metadata: Metadata = {
  title: "Serene Spa Booking",
  description: "Book appointments and manage Serene Spa schedule.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="antialiased">
      <body className="font-sans bg-background text-foreground">
        <div className="min-h-screen bg-gradient-to-b from-background via-white to-secondary/40">
          {children}
        </div>
      </body>
    </html>
  );
}
