import dayjs from 'dayjs';

export type PlanxAppointment = {
  id: string;
  title: string;
  clientName: string;
  coachName: string;
  measure: 'Massnahme 1' | 'Massnahme 2';
  start: string; // ISO local datetime
  end: string;
  location: string;
  description: string;
  color: string;
};

const STORAGE_KEY = 'planx.calendar.appointments.v1';
const listeners = new Set<() => void>();
const today = dayjs();
const seed: PlanxAppointment[] = [
  { id: 'demo-1', title: 'Coaching-Termin', clientName: 'Anna Müller', coachName: 'M. Schneider', measure: 'Massnahme 1', start: today.hour(9).minute(0).second(0).format('YYYY-MM-DDTHH:mm'), end: today.hour(10).minute(0).second(0).format('YYYY-MM-DDTHH:mm'), location: 'Raum 1', description: 'Erstgespräch und Zielplanung.', color: '#547b3d' },
  { id: 'demo-2', title: 'Bewerbungscoaching', clientName: 'David Weber', coachName: 'S. Fischer', measure: 'Massnahme 2', start: today.hour(11).minute(0).second(0).format('YYYY-MM-DDTHH:mm'), end: today.hour(12).minute(30).second(0).format('YYYY-MM-DDTHH:mm'), location: 'Online', description: 'Lebenslauf und Bewerbungsstrategie.', color: '#367ca5' },
  { id: 'demo-3', title: 'Einzelcoaching', clientName: 'Sara Hoffmann', coachName: 'M. Schneider', measure: 'Massnahme 1', start: today.add(1, 'day').hour(13).minute(0).second(0).format('YYYY-MM-DDTHH:mm'), end: today.add(1, 'day').hour(14).minute(0).second(0).format('YYYY-MM-DDTHH:mm'), location: 'Raum 2', description: 'Folgetermin.', color: '#a34d82' },
];

function read(): PlanxAppointment[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) { localStorage.setItem(STORAGE_KEY, JSON.stringify(seed)); return seed; }
    return JSON.parse(raw) as PlanxAppointment[];
  } catch { return seed; }
}
let cache: PlanxAppointment[] | null = null;
export function getAppointments(): PlanxAppointment[] { if (!cache) cache = read(); return cache; }
function publish(next: PlanxAppointment[]) { cache = next; localStorage.setItem(STORAGE_KEY, JSON.stringify(next)); listeners.forEach((listener) => listener()); }
export function subscribeAppointments(listener: () => void) { listeners.add(listener); return () => listeners.delete(listener); }
export function saveAppointment(appointment: PlanxAppointment) { const current = getAppointments(); const exists = current.some((item) => item.id === appointment.id); publish(exists ? current.map((item) => item.id === appointment.id ? appointment : item) : [...current, appointment]); }
export function deleteAppointment(id: string) { publish(getAppointments().filter((item) => item.id !== id)); }
export function saveAppointments(items: PlanxAppointment[]) { publish([...getAppointments(), ...items]); }
