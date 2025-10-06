import Link from "next/link";
import BookingForm from "../components/BookingForm";

const features = [
  {
    title: "Tailored Therapies",
    description: "Personalized treatments crafted by our expert therapists to restore balance and calm.",
  },
  {
    title: "Peaceful Sanctuary",
    description: "Luxurious treatment rooms, warm lighting, and soothing aromas welcome you in.",
  },
  {
    title: "Seamless Scheduling",
    description: "Book online in moments and receive gentle reminders before every appointment.",
  },
];

export default function HomePage() {
  return (
    <main className="relative overflow-hidden">
      <div className="absolute inset-x-0 -top-32 h-72 bg-subtle-wave opacity-40 blur-3xl" aria-hidden />
      <section className="relative mx-auto flex max-w-6xl flex-col gap-16 px-6 pb-20 pt-24 md:flex-row md:items-center">
        <div className="md:w-1/2 space-y-6">
          <span className="inline-flex items-center gap-2 rounded-full border border-primary/30 bg-primary/10 px-4 py-1 text-sm font-medium text-primary">
            Serene Spa • Est. tranquility
          </span>
          <h1 className="text-balance text-5xl font-light text-slate-900 md:text-6xl">
            Escape into restorative calm
          </h1>
          <p className="text-pretty text-lg text-muted-foreground md:text-xl">
            Reserve your next Swedish massage, hot stone therapy, or rejuvenating facial with ease. Our hand-picked team is
            here seven days a week from 10:00 to 20:00 to help you unwind.
          </p>
          <div className="flex flex-col gap-3 sm:flex-row">
            <Link
              href="#booking"
              className="inline-flex items-center justify-center rounded-md bg-primary px-6 py-3 text-base font-medium text-white shadow-lg shadow-primary/20 transition hover:bg-primary/90"
            >
              Book your appointment
            </Link>
            <Link
              href="mailto:hello@serenespa.com"
              className="inline-flex items-center justify-center rounded-md border border-primary/20 bg-white px-6 py-3 text-base font-medium text-primary shadow-sm transition hover:border-primary/40 hover:text-primary"
            >
              Ask a question
            </Link>
          </div>
          <div className="grid gap-3 text-sm text-muted-foreground sm:grid-cols-3">
            <div className="rounded-lg border border-white/60 bg-white/70 p-4 backdrop-blur">
              <p className="font-semibold text-slate-900">Hours</p>
              <p>Mon – Sun</p>
              <p>10:00 – 20:00</p>
            </div>
            <div className="rounded-lg border border-white/60 bg-white/70 p-4 backdrop-blur">
              <p className="font-semibold text-slate-900">Therapists</p>
              <p>Sophia • Daniel • Maya</p>
            </div>
            <div className="rounded-lg border border-white/60 bg-white/70 p-4 backdrop-blur">
              <p className="font-semibold text-slate-900">Next maintenance</p>
              <p>Oct 20, 2025</p>
            </div>
          </div>
        </div>
        <div className="md:w-1/2">
          <div id="booking" className="rounded-3xl border border-white/70 bg-white/90 p-6 shadow-xl shadow-cyan-100/40 backdrop-blur">
            <h2 className="text-2xl font-semibold text-slate-900">Reserve a time</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Select a treatment, choose your therapist, and secure your session in just a few steps.
            </p>
            <div className="mt-6">
              <BookingForm />
            </div>
          </div>
        </div>
      </section>

      <section className="bg-white/80 py-16">
        <div className="mx-auto flex max-w-5xl flex-col gap-10 px-6">
          <div className="text-center space-y-3">
            <h2 className="text-3xl font-semibold text-slate-900">Why guests love Serene Spa</h2>
            <p className="text-muted-foreground">
              Thoughtful details and soothing rituals create moments of stillness long after your visit.
            </p>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {features.map((feature) => (
              <div
                key={feature.title}
                className="h-full rounded-2xl border border-slate-100 bg-gradient-to-br from-white to-secondary/30 p-6 shadow-sm"
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
                  <span className="text-xl">✺</span>
                </div>
                <h3 className="mt-6 text-lg font-semibold text-slate-900">{feature.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}
