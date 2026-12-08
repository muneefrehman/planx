import { useState } from 'react';
import dayjs from 'dayjs';
import type { Dayjs } from 'dayjs';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import ChevronLeftRoundedIcon from '@mui/icons-material/ChevronLeftRounded';
import ChevronRightRoundedIcon from '@mui/icons-material/ChevronRightRounded';

const weekdays = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];

// Placeholder dot colors. The real calendar will take them from the events.
const dotColors = ['#5B8DEF', '#9B7BD4', '#3FA37E'];

// Placeholder: 0–3 dots per day, always the same for a given date
function dotsFor(date: Dayjs): string[] {
  const count = (date.date() * 7 + date.month() * 3) % 4;
  return dotColors.slice(0, count);
}

const arrowSx = {
  width: 24,
  height: 24,
  borderRadius: '50%',
  color: 'planx.textPrimary',
  '&:hover': { bgcolor: 'planx.navHoverBg' },
} as const;

export default function MiniCalendar() {
  const [month, setMonth] = useState(() => dayjs().startOf('month'));
  const today = dayjs();

  // 6 weeks, starting on the Sunday before the 1st
  const start = month.startOf('week');
  const days = Array.from({ length: 42 }, (_, i) => start.add(i, 'day'));

  return (
    <Box>
      {/* Month title + arrows */}
      <Stack
        direction="row"
        sx={{ alignItems: 'center', justifyContent: 'space-between', mb: 2.5 }}
      >
        <Typography sx={{ fontSize: 24, fontWeight: 400, color: 'planx.textPrimary' }}>
          {month.format('MMMM YYYY')}
        </Typography>
        <Stack direction="row" spacing={0.5}>
          <ButtonBase
            aria-label="Vorheriger Monat"
            onClick={() => setMonth((m) => m.subtract(1, 'month'))}
            sx={arrowSx}
          >
            <ChevronLeftRoundedIcon sx={{ fontSize: 20 }} />
          </ButtonBase>
          <ButtonBase
            aria-label="Nächster Monat"
            onClick={() => setMonth((m) => m.add(1, 'month'))}
            sx={arrowSx}
          >
            <ChevronRightRoundedIcon sx={{ fontSize: 20 }} />
          </ButtonBase>
        </Stack>
      </Stack>

      {/* Weekday labels + days */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: 'repeat(7, 1fr)',
          rowGap: 0.75,
          textAlign: 'center',
        }}
      >
        {weekdays.map((day) => (
          <Typography key={day} sx={{ fontSize: 9, color: 'planx.textSecondary', mb: 0.75 }}>
            {day}
          </Typography>
        ))}

        {days.map((date) => {
          const inMonth = date.month() === month.month();
          const isToday = date.isSame(today, 'day');
          return (
            <Box
              key={date.format('YYYY-MM-DD')}
              sx={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '2px',
              }}
            >
              <Box
                sx={{
                  width: 22,
                  height: 22,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  borderRadius: '50%',
                  fontSize: 11,
                  fontWeight: isToday ? 700 : 400,
                  color: inMonth ? 'planx.textPrimary' : 'planx.textSecondary',
                  bgcolor: isToday ? 'planx.navSelectedBg' : 'transparent',
                  border: isToday ? '1px solid' : 'none',
                  borderColor: 'planx.cardBorder',
                }}
              >
                {date.date()}
              </Box>
              {/* Event dots */}
              <Stack direction="row" spacing="2px" sx={{ height: 3 }}>
                {dotsFor(date).map((color) => (
                  <Box
                    key={color}
                    sx={{
                      width: 3,
                      height: 3,
                      borderRadius: '50%',
                      bgcolor: color,
                    }}
                  />
                ))}
              </Stack>
            </Box>
          );
        })}
      </Box>
    </Box>
  );
}
