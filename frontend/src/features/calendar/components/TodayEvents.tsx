import dayjs from 'dayjs';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useSyncExternalStore } from 'react';
import { getAppointments, subscribeAppointments } from '@/features/calendar/data/calendarStore';

export default function TodayEvents() {
  const appointments = useSyncExternalStore(subscribeAppointments, getAppointments, getAppointments);
  const todayEvents = appointments.filter((event) => dayjs(event.start).isSame(dayjs(), 'day')).sort((a, b) => a.start.localeCompare(b.start));
  return (
    <Box>
      <Typography sx={{ fontSize: 12, color: 'planx.textPrimary', mb: 1.5 }}>
        <Box component="span" sx={{ fontWeight: 700 }}>
          Heute Termine
        </Box>{' '}
        {dayjs().format('DD.MM.YYYY')}
      </Typography>

      <Stack spacing={1.25}>
        {todayEvents.map((event) => (
          <Box
            key={event.id}
            sx={{
              px: 1.5,
              py: 1,
              borderRadius: '6px',
              border: '1px solid',
              borderColor: 'planx.cardBorder',
              bgcolor: 'planx.navSelectedBg',
            }}
          >
            <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center' }}>
              <Box
                sx={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  bgcolor: event.color,
                  flexShrink: 0,
                }}
              />
              <Typography sx={{ fontSize: 10, color: 'planx.textSecondary' }}>
                {dayjs(event.start).format('HH:mm')} – {dayjs(event.end).format('HH:mm')}
              </Typography>
              
            </Stack>
            <Typography sx={{ fontSize: 11, color: 'planx.textPrimary', mt: 0.25 }}>
              {event.clientName} · {event.title}
            </Typography>
            <Typography sx={{ fontSize: 9, color: 'planx.textSecondary', mt: 0.25 }}>{event.coachName} · {event.location || 'Ort offen'}</Typography>
          </Box>
        ))}
        {todayEvents.length === 0 && <Typography fontSize={11} color="text.secondary">Keine Termine für heute.</Typography>}
      </Stack>
    </Box>
  );
}
