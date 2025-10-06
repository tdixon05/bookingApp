"use client";

import { useEffect, useState } from "react";
import dayjs from "dayjs";

import { AdminBookingListItem, fetchAdminBookings } from "../lib/api";

export default function AdminBookingsTable({ token }: { token: string | null }) {
  const [bookings, setBookings] = useState<AdminBookingListItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    const load = async () => {
      try {
        const data = await fetchAdminBookings();
        setBookings(data);
      } catch (err) {
        console.error(err);
        setError("Failed to load bookings.");
      }
    };
    load();
  }, [token]);

  if (!token) {
    return (
      <div className="rounded-2xl border border-dashed border-primary/30 bg-primary/5 px-6 py-8 text-center text-sm text-muted-foreground">
        Log in to view upcoming bookings.
      </div>
    );
  }

  if (error) {
    return <p className="px-4 py-6 text-center text-sm text-red-500">{error}</p>;
  }

  if (bookings.length === 0) {
    return (
      <div className="rounded-2xl border border-slate-100 bg-white px-6 py-8 text-center text-sm text-muted-foreground">
        No bookings yet. New appointments appear here instantly.
      </div>
    );
  }

  return (
    <table className="min-w-full divide-y divide-slate-100 text-sm">
      <thead className="bg-secondary/40 text-left text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        <tr>
          <th className="px-4 py-3">Guest</th>
          <th className="px-4 py-3">Service</th>
          <th className="px-4 py-3">Therapist</th>
          <th className="px-4 py-3">Schedule</th>
          <th className="px-4 py-3">Status</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-slate-100 bg-white/80">
        {bookings.map((booking) => (
          <tr key={booking.id}>
            <td className="px-4 py-3 text-slate-900">
              <div className="font-semibold">{booking.customer_name}</div>
              <div className="text-xs text-muted-foreground">{booking.customer_email}</div>
            </td>
            <td className="px-4 py-3 text-slate-900">{booking.service_name}</td>
            <td className="px-4 py-3 text-slate-900">{booking.staff_name}</td>
            <td className="px-4 py-3 text-slate-900">
              {dayjs(booking.start_at).format("MMM D, YYYY h:mm A")}
            </td>
            <td className="px-4 py-3">
              <span className="inline-flex items-center rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">
                {booking.status}
              </span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
