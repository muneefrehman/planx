import dayjs from 'dayjs';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import VideocamOutlinedIcon from '@mui/icons-material/VideocamOutlined';

interface TodayEvent {
  id: number;
  time: string;
  title: string;
  color: string;
  link?: string;
  online?: boolean;
}

// Sample data: replace with real events later
const events: TodayEvent[] = [
  {
    id: 1,
    time: '8:30 – 9:00 AM',
    title: 'Monthly catch-up',
    color: '#5B8DEF',
  },
  {
    id: 2,
    time: '8:30 – 9:00 AM',
    title: 'Quarterly review',
    color: '#5B8DEF',
    link: 'https://zoom.us/j/1983475281',
    online: true,
  },
  {
    id: 3,
    time: '8:30 – 9:00 AM',
    title: 'Visit to discuss improvements',
    color: '#F2C94C',
    online: true,
  },
];

export default function TodayEvents() {
  return (
    <Box>
      <Typography sx={{ fontSize: 12, color: 'planx.textPrimary', mb: 1.5 }}>
        <Box component="span" sx={{ fontWeight: 700 }}>
          Heute Termine
        </Box>{' '}
        {dayjs().format('DD.MM.YYYY')}
      </Typography>

      <Stack spacing={1.25}>
        {events.map((event) => (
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
                {event.time}
              </Typography>
              {event.online && (
                <VideocamOutlinedIcon sx={{ fontSize: 12, color: 'planx.textSecondary' }} />
              )}
            </Stack>
            <Typography sx={{ fontSize: 11, color: 'planx.textPrimary', mt: 0.25 }}>
              {event.title}
            </Typography>
            {event.link && (
              <Typography
                sx={{
                  fontSize: 9,
                  color: 'planx.textSecondary',
                  mt: 0.25,
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                }}
              >
                {event.link}
              </Typography>
            )}
          </Box>
        ))}
      </Stack>
    </Box>
  );
}
