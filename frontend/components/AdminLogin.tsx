"use client";

import { useState } from "react";

import { adminLogin, setAdminToken } from "../lib/api";

interface AdminLoginProps {
  onLoggedIn(token: string): void;
}

export default function AdminLogin({ onLoggedIn }: AdminLoginProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const tokens = await adminLogin(email, password);
      setAdminToken(tokens.access_token);
      onLoggedIn(tokens.access_token);
    } catch (err) {
      console.error(err);
      setError("Login failed. Check credentials.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="space-y-2">
        <label className="text-sm font-medium text-slate-900">Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
          placeholder="therapist@serenespa.com"
          required
        />
      </div>
      <div className="space-y-2">
        <label className="text-sm font-medium text-slate-900">Password</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
          placeholder="••••••••"
          required
        />
      </div>
      <button
        type="submit"
        className="w-full rounded-xl bg-primary px-4 py-3 text-base font-semibold text-white shadow-lg shadow-primary/20 transition hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-primary/40 disabled:cursor-not-allowed disabled:opacity-70"
        disabled={loading}
      >
        {loading ? "Signing in..." : "Sign in"}
      </button>
      {error && <p className="text-sm text-red-500">{error}</p>}
    </form>
  );
}
