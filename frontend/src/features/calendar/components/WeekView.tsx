import { useState } from 'react';
import dayjs from 'dayjs';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import InputBase from '@mui/material/InputBase';
import useMediaQuery from '@mui/material/useMediaQuery';
import { useTheme } from '@mui/material/styles';
import ChevronLeftRoundedIcon from '@mui/icons-material/ChevronLeftRounded';
import ChevronRightRoundedIcon from '@mui/icons-material/ChevronRightRounded';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import type { EventColor } from '@/app/theme/planxTokens';

// Time grid settings
const FIRST_HOUR = 8;
const LAST_HOUR = 18; // grid ends at 18:00
const HOUR_HEIGHT = 64; // px per hour
const TIME_COL = 56; // width of the time column
const TIME_COL_PHONE = 44;

const hours = Array.from({ length: LAST_HOUR - FIRST_HOUR }, (_, i) => FIRST_HOUR + i);

type View = 'day' | 'week' | 'month' | 'year';

const views: { value: View; label: string }[] = [
  { value: 'day', label: 'Day' },
  { value: 'week', label: 'Week' },
  { value: 'month', label: 'Month' },
  { value: 'year', label: 'Year' },
];

interface SampleEvent {
  id: number;
  day: number; // 0 = Sunday … 6 = Saturday
  start: number; // hours, e.g. 8.5 = 8:30
  end: number;
  title: string;
  color: EventColor;
  lane?: 0 | 1; // which half, for events side by side
  lanes?: 1 | 2; // 2 = two events side by side
  nested?: boolean; // drawn on top of an earlier event, slightly indented
}

// Sample data, laid out like the Figma design. Replace with real events later.
const sampleEvents: SampleEvent[] = [
  {
    id: 1,
    day: 1,
    start: 8.5,
    end: 11.5,
    title: 'New Employee Welcome',
    color: 'green',
  },
  {
    id: 2,
    day: 1,
    start: 11.5,
    end: 14.5,
    title: 'New Employee Welcome',
    color: 'plum',
  },
  {
    id: 3,
    day: 1,
    start: 12,
    end: 14.5,
    title: 'New Employee Welcome',
    color: 'lavender',
    nested: true,
  },
  {
    id: 4,
    day: 2,
    start: 9,
    end: 12,
    title: 'New Employee Welcome',
    color: 'teal',
  },
  {
    id: 5,
    day: 2,
    start: 12,
    end: 15,
    title: 'New Employee Welcome',
    color: 'lavender',
    lane: 0,
    lanes: 2,
  },
  {
    id: 6,
    day: 2,
    start: 12,
    end: 15,
    title: 'New Employee Welcome',
    color: 'red',
    lane: 1,
    lanes: 2,
  },
  {
    id: 7,
    day: 3,
    start: 8,
    end: 11,
    title: 'New Employee Welcome',
    color: 'olive',
  },
  {
    id: 8,
    day: 3,
    start: 11,
    end: 14,
    title: 'New Employee Welcome',
    color: 'blue',
  },
  {
    id: 9,
    day: 4,
    start: 8,
    end: 11,
    title: 'New Employee Welcome',
    color: 'teal',
  },
  {
    id: 10,
    day: 4,
    start: 8.75,
    end: 11.75,
    title: 'New Employee Welcome',
    color: 'magenta',
    nested: true,
  },
  {
    id: 11,
    day: 4,
    start: 11.75,
    end: 14.75,
    title: 'New Employee Welcome',
    color: 'green',
  },
  {
    id: 12,
    day: 5,
    start: 9,
    end: 12,
    title: 'New Employee Welcome',
    color: 'lavender',
    lane: 0,
    lanes: 2,
  },
  {
    id: 13,
    day: 5,
    start: 9,
    end: 12,
    title: 'New Employee Welcome',
    color: 'red',
    lane: 1,
    lanes: 2,
  },
  {
    id: 14,
    day: 5,
    start: 13,
    end: 15.75,
    title: 'New Employee Welcome',
    color: 'plum',
  },
  {
    id: 15,
    day: 5,
    start: 13.5,
    end: 16,
    title: 'New Employee Welcome',
    color: 'lavender',
    nested: true,
  },
];

// 8.5 → "8:30 AM"
function formatTime(hours: number): string {
  const h = Math.floor(hours);
  const m = Math.round((hours - h) * 60);
  const suffix = h >= 12 ? 'PM' : 'AM';
  const h12 = h % 12 === 0 ? 12 : h % 12;
  return `${h12}:${String(m).padStart(2, '0')} ${suffix}`;
}

const segmentSx = {
  display: 'flex',
  alignItems: 'center',
  height: 28,
  p: '2px',
  borderRadius: '10px',
  bgcolor: 'planx.navSelectedBg',
} as const;

const arrowSx = {
  width: 24,
  height: '100%',
  borderRadius: '8px',
  color: 'planx.textPrimary',
  '&:hover': { bgcolor: 'planx.navHoverBg' },
} as const;

function EventBlock({ event }: { event: SampleEvent }) {
  const lanes = event.lanes ?? 1;
  const lane = event.lane ?? 0;
  const top = (event.start - FIRST_HOUR) * HOUR_HEIGHT;
  const height = (event.end - event.start) * HOUR_HEIGHT;
  const width = 100 / lanes;
  const indent = event.nested ? 14 : 3;

  return (
    <Box
      sx={(theme) => {
        const colors = (theme.vars || theme).palette.planx.events[event.color];
        return {
          position: 'absolute',
          top: top + 1,
          height: height - 2,
          left: `calc(${lane * width}% + ${indent}px)`,
          width: `calc(${width}% - ${indent + 3}px)`,
          zIndex: event.nested ? 2 : 1,
          p: '6px 8px',
          borderRadius: '8px',
          overflow: 'hidden',
          bgcolor: colors.bg,
          color: colors.text,
          boxShadow: event.nested ? '0 0 0 1px rgba(0, 0, 0, 0.25)' : 'none',
        };
      }}
    >
      <Typography sx={{ fontSize: 10, color: 'inherit' }}>{formatTime(event.start)}</Typography>
      <Typography
        sx={{
          fontSize: 10,
          fontWeight: 600,
          lineHeight: 1.3,
          color: 'inherit',
        }}
      >
        {event.title}
      </Typography>
    </Box>
  );
}

export default function WeekView() {
  const theme = useTheme();
  // noSsr: get the right answer on the first render (no week-view flash on phones)
  const isPhone = useMediaQuery(theme.breakpoints.down('sm'), { noSsr: true });

  const today = dayjs();
  const [selectedDay, setSelectedDay] = useState(() => today.startOf('day'));
  const [view, setView] = useState<View>('week');

  const weekStart = selectedDay.startOf('week');
  const days = Array.from({ length: 7 }, (_, i) => weekStart.add(i, 'day'));
  const isCurrentWeek = weekStart.isSame(today.startOf('week'), 'day');

  // Phone: one day. Otherwise: the whole week
  const gridDays = isPhone ? [selectedDay] : days;
  const step: 'day' | 'week' = isPhone ? 'day' : 'week';

  let label: string;
  if (isPhone) {
    label = selectedDay.isSame(today, 'day') ? 'Heute' : selectedDay.format('ddd, D.M.');
  } else {
    label = isCurrentWeek
      ? 'Diese Woche'
      : `${weekStart.format('D.M.')} – ${weekStart.add(6, 'day').format('D.M.')}`;
  }

  // Same columns for the day headers and the grid, so they line up
  const columns = `${isPhone ? TIME_COL_PHONE : TIME_COL}px repeat(${gridDays.length}, 1fr)`;

  return (
    <Box sx={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
      {/* Toolbar */}
      <Stack
        direction="row"
        sx={{
          flexWrap: 'wrap', // narrow tablets: the search moves to its own row
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 2,
          px: { xs: 2, sm: 2.5 },
          py: 2,
        }}
      >
        {/* Day / week navigation */}
        <Box sx={segmentSx}>
          <ButtonBase
            aria-label={isPhone ? 'Vorheriger Tag' : 'Vorherige Woche'}
            onClick={() => setSelectedDay((d) => d.subtract(1, step))}
            sx={arrowSx}
          >
            <ChevronLeftRoundedIcon sx={{ fontSize: 18 }} />
          </ButtonBase>
          <ButtonBase
            onClick={() => setSelectedDay(today.startOf('day'))}
            sx={{
              minWidth: 96,
              height: '100%',
              px: 1.5,
              borderRadius: '8px',
              fontFamily: 'inherit',
              fontSize: 12,
              color: 'planx.textPrimary',
            }}
          >
            {label}
          </ButtonBase>
          <ButtonBase
            aria-label={isPhone ? 'Nächster Tag' : 'Nächste Woche'}
            onClick={() => setSelectedDay((d) => d.add(1, step))}
            sx={arrowSx}
          >
            <ChevronRightRoundedIcon sx={{ fontSize: 18 }} />
          </ButtonBase>
        </Box>

        {/* Day / Week / Month / Year (not on phones) */}
        <Box
          role="group"
          aria-label="Ansicht"
          sx={{ ...segmentSx, display: { xs: 'none', sm: 'flex' } }}
        >
          {views.map((option) => {
            const active = view === option.value;
            return (
              <ButtonBase
                key={option.value}
                aria-pressed={active}
                onClick={() => setView(option.value)}
                sx={{
                  height: '100%',
                  px: 1.75,
                  borderRadius: '8px',
                  fontFamily: 'inherit',
                  fontSize: 12,
                  color: active ? 'planx.pageBg' : 'planx.textSecondary',
                  bgcolor: active ? 'planx.textPrimary' : 'transparent',
                }}
              >
                {option.label}
              </ButtonBase>
            );
          })}
        </Box>

        {/* Search (not on phones: the page search is right above) */}
        <Box
          sx={{
            display: { xs: 'none', sm: 'flex' },
            alignItems: 'center',
            gap: 1,
            width: { sm: '100%', md: 200 },
            height: 28,
            px: 1.25,
            borderRadius: '10px',
            bgcolor: 'planx.navSelectedBg',
            color: 'planx.textSecondary',
          }}
        >
          <SearchRoundedIcon sx={{ fontSize: 16 }} />
          <InputBase
            placeholder="Search"
            inputProps={{ 'aria-label': 'Termine suchen' }}
            sx={{
              flex: 1,
              fontSize: 12,
              color: 'planx.textPrimary',
              '& input::placeholder': {
                color: 'planx.textSecondary',
                opacity: 1,
              },
            }}
          />
        </Box>
      </Stack>

      {/* Day headers */}
      {isPhone ? (
        // Phone: tappable strip with the 7 days of the week
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: 'repeat(7, 1fr)',
            px: 1.5,
            pb: 1,
            borderBottom: '1px solid',
            borderColor: 'planx.gridLine',
          }}
        >
          {days.map((date) => {
            const isToday = date.isSame(today, 'day');
            const isSelected = date.isSame(selectedDay, 'day');
            return (
              <ButtonBase
                key={date.format('YYYY-MM-DD')}
                onClick={() => setSelectedDay(date)}
                aria-pressed={isSelected}
                aria-label={date.format('dddd, D. MMMM')}
                sx={{
                  flexDirection: 'column',
                  py: 0.75,
                  mx: '2px',
                  borderRadius: '8px',
                  fontFamily: 'inherit',
                  border: '1px solid',
                  borderColor: isSelected ? 'planx.cardBorder' : 'transparent',
                  bgcolor: isToday
                    ? 'planx.todayBg'
                    : isSelected
                      ? 'planx.navSelectedBg'
                      : 'transparent',
                  color: isToday ? 'planx.todayText' : 'planx.textPrimary',
                }}
              >
                <Typography sx={{ fontSize: 9, fontWeight: 600, color: 'inherit' }}>
                  {date.format('dd').toUpperCase()}
                </Typography>
                <Typography sx={{ fontSize: 16, lineHeight: 1.2, color: 'inherit' }}>
                  {date.date()}
                </Typography>
              </ButtonBase>
            );
          })}
        </Box>
      ) : (
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: columns,
            px: 2.5,
            pb: 1,
            borderBottom: '1px solid',
            borderColor: 'planx.gridLine',
          }}
        >
          <Box />
          {days.map((date) => {
            const isToday = date.isSame(today, 'day');
            return (
              <Box key={date.format('YYYY-MM-DD')} sx={{ px: 1 }}>
                <Box
                  sx={{
                    display: 'inline-flex',
                    flexDirection: 'column',
                    px: 0.75,
                    py: 0.25,
                    borderRadius: '6px',
                    bgcolor: isToday ? 'planx.todayBg' : 'transparent',
                    color: isToday ? 'planx.todayText' : 'planx.textPrimary',
                  }}
                >
                  <Typography sx={{ fontSize: 9, fontWeight: 600, color: 'inherit' }}>
                    {date.format('ddd').toUpperCase()}
                  </Typography>
                  <Typography sx={{ fontSize: 20, lineHeight: 1.1, color: 'inherit' }}>
                    {date.date()}
                  </Typography>
                </Box>
              </Box>
            );
          })}
        </Box>
      )}

      {/* Time grid (scrolls vertically) */}
      <Box
        sx={{
          flex: 1,
          minHeight: 0,
          overflowY: 'auto',
          px: { xs: 1.5, sm: 2.5 },
          pt: 1.5,
          pb: 2,
        }}
      >
        <Box sx={{ display: 'grid', gridTemplateColumns: columns }}>
          {/* Hour labels */}
          <Box>
            {hours.map((hour) => (
              <Box key={hour} sx={{ height: HOUR_HEIGHT, position: 'relative' }}>
                <Typography
                  sx={{
                    position: 'absolute',
                    top: -6,
                    fontSize: 9,
                    color: 'planx.textSecondary',
                  }}
                >
                  {hour}:00
                </Typography>
              </Box>
            ))}
          </Box>

          {/* Day columns with hour lines */}
          {gridDays.map((date) => (
            <Box
              key={date.format('YYYY-MM-DD')}
              sx={(theme) => {
                const line = (theme.vars || theme).palette.planx.gridLine;
                return {
                  position: 'relative',
                  height: hours.length * HOUR_HEIGHT,
                  borderLeft: `1px solid ${line}`,
                  backgroundImage: `repeating-linear-gradient(to bottom, ${line} 0, ${line} 1px, transparent 1px, transparent ${HOUR_HEIGHT}px)`,
                };
              }}
            >
              {isCurrentWeek &&
                sampleEvents
                  .filter((event) => event.day === date.day())
                  .map((event) => <EventBlock key={event.id} event={event} />)}
            </Box>
          ))}
        </Box>
      </Box>
    </Box>
  );
}
