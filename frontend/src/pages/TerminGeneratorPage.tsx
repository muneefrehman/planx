import { useState } from 'react';
import dayjs from 'dayjs';
import { Alert, Box, Button, FormControl, InputLabel, MenuItem, Paper, Select, Stack, TextField, Typography } from '@mui/material';
import AutoAwesomeRoundedIcon from '@mui/icons-material/AutoAwesomeRounded';
import { saveAppointments, type PlanxAppointment } from '@/features/calendar/data/calendarStore';

export function TerminGeneratorPage() {
  const [clientName, setClientName] = useState('');
  const [coachName, setCoachName] = useState('');
  const [measure, setMeasure] = useState<'Massnahme 1' | 'Massnahme 2'>('Massnahme 1');
  const [startDate, setStartDate] = useState(dayjs().format('YYYY-MM-DD'));
  const [totalUE, setTotalUE] = useState(20);
  const [uePerAppointment, setUePerAppointment] = useState(2);
  const [appointmentsPerWeek, setAppointmentsPerWeek] = useState(2);
  const [location, setLocation] = useState('');
  const [preview, setPreview] = useState<PlanxAppointment[]>([]);
  const [message, setMessage] = useState('');

  // Temporary preview scheduler: deterministic weekday distribution for UI testing.
  // It is intentionally not presented as a port of the Python backtracking algorithm.
  const generatePreview = () => {
    setMessage('');
    if (!clientName.trim() || !coachName.trim() || totalUE <= 0 || uePerAppointment <= 0 || appointmentsPerWeek <= 0) { setMessage('Bitte fülle alle Pflichtfelder mit gültigen Werten aus.'); return; }
    const count = Math.ceil(totalUE / uePerAppointment);
    const slots = Math.min(appointmentsPerWeek, 5);
    const result: PlanxAppointment[] = Array.from({ length: count }, (_, index) => {
      const week = Math.floor(index / slots);
      const weekday = (index % slots) + 1; // Monday-Friday
      const start = dayjs(startDate).startOf('week').add(week, 'week').add(weekday, 'day').hour(9).minute(0);
      const thisUE = Math.min(uePerAppointment, totalUE - index * uePerAppointment);
      const minutes = thisUE * 45;
      return { id: `preview-${index}`, title: 'Coaching-Termin', clientName: clientName.trim(), coachName: coachName.trim(), measure, start: start.format('YYYY-MM-DDTHH:mm'), end: start.add(minutes, 'minute').format('YYYY-MM-DDTHH:mm'), location, description: `${thisUE} UE · ${measure}`, color: measure === 'Massnahme 1' ? '#547b3d' : '#367ca5' };
    });
    setPreview(result);
  };
  const confirm = () => { saveAppointments(preview.map((item) => ({ ...item, id: crypto.randomUUID() }))); setMessage(`${preview.length} Termine wurden lokal im PlanX-Kalender gespeichert.`); setPreview([]); };

  return <Box sx={{ maxWidth: 1050, mx: 'auto' }}><Typography variant="h5" fontWeight={650}>Coaching-Termine generieren</Typography><Typography color="text.secondary" mb={3}>Erstelle einen Terminplan für eine Maßnahme und prüfe ihn vor dem Speichern.</Typography><Paper variant="outlined" sx={{ p: { xs: 2, md: 3 }, borderRadius: 3 }}><Stack spacing={2}><Alert severity="info">Prototyp: Diese Version erstellt einen einfachen Vorschauplan zur Prüfung der Oberfläche. Die originale Python-Planungs- und Backtracking-Logik wird separat in Java portiert und gegen Referenzergebnisse getestet, bevor sie produktiv verwendet wird.</Alert><Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 2 }}><TextField label="Teilnehmer Vor- und Nachname" value={clientName} onChange={(e) => setClientName(e.target.value)} required /><TextField label="Coach Vor- und Nachname" value={coachName} onChange={(e) => setCoachName(e.target.value)} required /><FormControl><InputLabel>Maßnahme</InputLabel><Select label="Maßnahme" value={measure} onChange={(e) => setMeasure(e.target.value as typeof measure)}><MenuItem value="Massnahme 1">Maßnahme 1</MenuItem><MenuItem value="Massnahme 2">Maßnahme 2</MenuItem></Select></FormControl><TextField label="Startdatum" type="date" InputLabelProps={{ shrink: true }} value={startDate} onChange={(e) => setStartDate(e.target.value)} /><TextField label="Gesamt-UE" type="number" inputProps={{ min: 1 }} value={totalUE} onChange={(e) => setTotalUE(Number(e.target.value))} /><TextField label="UE pro Termin" type="number" inputProps={{ min: 1 }} value={uePerAppointment} onChange={(e) => setUePerAppointment(Number(e.target.value))} /><TextField label="Termine pro Woche" type="number" inputProps={{ min: 1, max: 5 }} value={appointmentsPerWeek} onChange={(e) => setAppointmentsPerWeek(Number(e.target.value))} /><TextField label="Ort / Raum" value={location} onChange={(e) => setLocation(e.target.value)} /></Box><Button variant="contained" startIcon={<AutoAwesomeRoundedIcon />} onClick={generatePreview} sx={{ alignSelf: 'flex-start' }}>Vorschau generieren</Button>{message && <Alert severity="success">{message}</Alert>}</Stack></Paper>
    {preview.length > 0 && <Paper variant="outlined" sx={{ mt: 2, p: 2, borderRadius: 3 }}><Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}><Box><Typography fontWeight={650}>Vorschau</Typography><Typography color="text.secondary" fontSize={13}>{preview.length} Termine · {totalUE} UE</Typography></Box><Button variant="contained" onClick={confirm}>Alle Termine speichern</Button></Stack>{preview.map((item, index) => <Stack key={item.id} direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" sx={{ py: 1, borderTop: '1px solid', borderColor: 'divider' }}><Typography fontWeight={600}>{index + 1}. {dayjs(item.start).format('ddd, DD.MM.YYYY')}</Typography><Typography>{dayjs(item.start).format('HH:mm')}–{dayjs(item.end).format('HH:mm')}</Typography><Typography color="text.secondary">{item.description}</Typography></Stack>)}</Paper>}
  </Box>;
}
