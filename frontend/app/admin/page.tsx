"use client";

import { useState } from "react";

import AdminBookingsTable from "../../components/AdminBookingsTable";
import AdminLogin from "../../components/AdminLogin";

export default function AdminPage() {
  const [token, setToken] = useState<string | null>(null);

  return (
    <main className="relative overflow-hidden">
      <div className="absolute inset-x-0 top-0 h-72 bg-subtle-wave opacity-30 blur-3xl" aria-hidden />
      <div className="relative mx-auto flex max-w-6xl flex-col gap-12 px-6 pb-24 pt-24">
        <header className="space-y-4 text-center md:text-left">
          <span className="inline-flex w-fit items-center gap-2 rounded-full border border-primary/30 bg-primary/10 px-4 py-1 text-xs font-semibold uppercase tracking-wider text-primary">
            Team access
          </span>
          <div className="space-y-2">
            <h1 className="text-4xl font-semibold text-slate-900">Admin dashboard</h1>
            <p className="text-base text-muted-foreground md:w-3/4">
              Sign in to manage services, staff availability, and keep an eye on upcoming bookings in one calming view.
            </p>
          </div>
        </header>

        <div className="grid gap-8 md:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
          <div className="h-full rounded-3xl border border-white/70 bg-white/90 p-6 shadow-xl shadow-cyan-100/30 backdrop-blur">
            <h2 className="text-xl font-semibold text-slate-900">Therapist sign-in</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Secure access for team members. Credentials are provided by the spa owner.
            </p>
            <div className="mt-6">
              <AdminLogin onLoggedIn={setToken} />
            </div>
          </div>
          <div className="rounded-3xl border border-slate-100 bg-white/90 p-6 shadow-lg shadow-slate-200/40 backdrop-blur">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h2 className="text-xl font-semibold text-slate-900">Upcoming bookings</h2>
              <p className="text-xs uppercase tracking-wider text-primary">Live sync</p>
            </div>
            <div className="mt-4 overflow-hidden rounded-2xl border border-slate-100">
              <AdminBookingsTable token={token} />
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
