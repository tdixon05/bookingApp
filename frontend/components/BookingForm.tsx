"use client";

import { useEffect, useMemo, useState } from "react";
import dayjs from "dayjs";
import clsx from "clsx";

import {
  AvailabilitySlot,
  BookingRequest,
  Service,
  fetchServices,
  checkAvailability,
  createBooking,
} from "../lib/api";

interface BookingFormProps {
  defaultDate?: string;
}

const today = dayjs().format("YYYY-MM-DD");

export default function BookingForm({ defaultDate = today }: BookingFormProps) {
  const [services, setServices] = useState<Service[]>([]);
  const [selectedService, setSelectedService] = useState<string>("");
  const [selectedDate, setSelectedDate] = useState<string>(defaultDate);
  const [slots, setSlots] = useState<AvailabilitySlot[]>([]);
  const [selectedSlot, setSelectedSlot] = useState<AvailabilitySlot | null>(null);
  const [customerName, setCustomerName] = useState("");
  const [customerEmail, setCustomerEmail] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    fetchServices()
      .then((data) => {
        setServices(data);
        setStatus(null);
      })
      .catch(() => setStatus("Failed to load services"));
  }, []);

  useEffect(() => {
    if (!selectedService || !selectedDate) {
      setSlots([]);
      setSelectedSlot(null);
      return;
    }
    setSelectedSlot(null);
    const load = async () => {
      try {
        const data = await checkAvailability({
          serviceId: selectedService,
          dateFrom: selectedDate,
          dateTo: selectedDate,
        });
        setSlots(data);
      } catch (error) {
        console.error(error);
        setStatus("Could not load availability for that day.");
      }
    };
    load();
  }, [selectedService, selectedDate]);

  const groupedSlots = useMemo(() => {
    const groups = new Map<string, AvailabilitySlot[]>();
    for (const slot of slots) {
      const list = groups.get(slot.staff_id) ?? [];
      list.push(slot);
      groups.set(slot.staff_id, list);
    }
    return groups;
  }, [slots]);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!selectedSlot || !selectedService) return;
    setIsSubmitting(true);
    setStatus(null);
    try {
      const payload: BookingRequest = {
        serviceId: selectedService,
        staffId: selectedSlot.staff_id,
        customerName,
        customerEmail,
        startAt: selectedSlot.start_at,
      };
      await createBooking(payload);
      setStatus("Booking confirmed! Check your email for details.");
      setCustomerName("");
      setCustomerEmail("");
      setSelectedSlot(null);
    } catch (error) {
      console.error(error);
      setStatus("Unable to complete booking. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-7">
      <div className="space-y-2">
        <label htmlFor="service" className="text-sm font-medium text-slate-900">
          Service
        </label>
        <div className="relative">
          <select
            id="service"
            value={selectedService}
            onChange={(e) => setSelectedService(e.target.value)}
            className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
            required
          >
            <option value="">Select a service</option>
            {services.map((service) => (
              <option key={service.id} value={service.id}>
                {service.name} • {service.duration_minutes} mins • ${service.price_cents / 100}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="space-y-2">
        <label htmlFor="date" className="text-sm font-medium text-slate-900">
          Date
        </label>
        <input
          id="date"
          type="date"
          value={selectedDate}
          onChange={(e) => setSelectedDate(e.target.value)}
          className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
          min={today}
          required
        />
      </div>

      <div className="space-y-3">
        <p className="text-sm font-medium text-slate-900">Available times</p>
        {slots.length === 0 && (
          <p className="rounded-lg border border-dashed border-primary/30 bg-primary/5 px-4 py-3 text-sm text-muted-foreground">
            No openings for this date yet. Try another day or check back soon.
          </p>
        )}
        <div className="space-y-5">
          {Array.from(groupedSlots.entries()).map(([staffId, staffSlots]) => (
            <div key={staffId} className="rounded-2xl border border-slate-100 bg-white/80 p-4 shadow-inner shadow-slate-100">
              <h4 className="text-sm font-semibold text-slate-900">
                {staffSlots[0]?.staff_name}
              </h4>
              <div className="mt-3 flex flex-wrap gap-2">
                {staffSlots.map((slot) => {
                  const label = dayjs(slot.start_at).format("h:mm A");
                  const isActive = selectedSlot?.start_at === slot.start_at;
                  return (
                    <button
                      key={slot.start_at}
                      type="button"
                      onClick={() => setSelectedSlot(slot)}
                      className={clsx(
                        "rounded-full border px-4 py-1.5 text-sm transition focus:outline-none focus:ring-2 focus:ring-primary/40",
                        isActive
                          ? "border-primary bg-primary text-white shadow-lg shadow-primary/20"
                          : "border-slate-200 bg-white text-slate-700 hover:border-primary/40 hover:bg-primary/5"
                      )}
                    >
                      {label}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-2">
          <label htmlFor="name" className="text-sm font-medium text-slate-900">
            Your name
          </label>
          <input
            id="name"
            value={customerName}
            onChange={(e) => setCustomerName(e.target.value)}
            className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
            placeholder="Guest name"
            required
          />
        </div>
        <div className="space-y-2">
          <label htmlFor="email" className="text-sm font-medium text-slate-900">
            Email
          </label>
          <input
            id="email"
            type="email"
            value={customerEmail}
            onChange={(e) => setCustomerEmail(e.target.value)}
            className="block w-full rounded-xl border border-input bg-white px-4 py-3 text-sm shadow-inner shadow-slate-100 transition focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/30"
            placeholder="you@example.com"
            required
          />
        </div>
      </div>

      <button
        type="submit"
        className="w-full rounded-xl bg-primary px-4 py-3 text-base font-semibold text-white shadow-lg shadow-primary/20 transition hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-primary/40 disabled:cursor-not-allowed disabled:opacity-70"
        disabled={!selectedSlot || isSubmitting}
      >
        {isSubmitting ? "Booking..." : "Book appointment"}
      </button>

      {status && (
        <p
          className={clsx(
            "text-center text-sm",
            status.startsWith("Booking confirmed") ? "text-emerald-600" : "text-red-500"
          )}
        >
          {status}
        </p>
      )}
    </form>
  );
}
