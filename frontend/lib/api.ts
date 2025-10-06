import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1",
  timeout: 10_000,
});

let adminToken: string | null = null;

export function setAdminToken(token: string | null) {
  adminToken = token;
}

api.interceptors.request.use((config) => {
  if (adminToken && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${adminToken}`;
  }
  return config;
});

export interface Service {
  id: string;
  name: string;
  duration_minutes: number;
  price_cents: number;
  description?: string | null;
}

export interface Staff {
  id: string;
  name: string;
  email?: string | null;
}

export interface AvailabilitySlot {
  staff_id: string;
  staff_name: string;
  start_at: string;
  end_at: string;
}

export interface BookingRequest {
  serviceId: string;
  staffId: string;
  customerName: string;
  customerEmail: string;
  startAt: string;
}

export interface AdminLoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AdminBookingListItem {
  id: string;
  service_id: string;
  staff_id: string;
  customer_name: string;
  customer_email: string;
  start_at: string;
  end_at: string;
  status: string;
  service_name: string;
  staff_name: string;
}

export async function fetchServices() {
  const { data } = await api.get<Service[]>("/services");
  return data;
}

export async function fetchStaff() {
  const { data } = await api.get<Staff[]>("/staff");
  return data;
}

export async function checkAvailability(payload: {
  serviceId: string;
  dateFrom: string;
  dateTo: string;
}) {
  const { data } = await api.post<AvailabilitySlot[]>("/bookings/availability", {
    service_id: payload.serviceId,
    date_range: { from: payload.dateFrom, to: payload.dateTo },
  });
  return data;
}

export async function createBooking(payload: BookingRequest) {
  const { data } = await api.post("/bookings", {
    service_id: payload.serviceId,
    staff_id: payload.staffId,
    customer_name: payload.customerName,
    customer_email: payload.customerEmail,
    start_at: payload.startAt,
  });
  return data;
}

export async function adminLogin(email: string, password: string) {
  const { data } = await api.post<AdminLoginResponse>("/auth/login", { email, password });
  return data;
}

export async function fetchAdminBookings() {
  const { data } = await api.get<AdminBookingListItem[]>("/bookings");
  return data;
}

export default api;
