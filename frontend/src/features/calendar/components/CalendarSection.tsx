import Box from '@mui/material/Box';
import MiniCalendar from './MiniCalendar';
import TodayEvents from './TodayEvents';
import WeekView from './WeekView';

export default function CalendarSection() {
  return (
    <Box
      sx={{
        display: 'flex',
        // Desktop: side by side. Below 1200px: week view on top, the rest below
        flexDirection: { xs: 'column', lg: 'row' },
        mt: '20px',
        height: { xs: 'auto', lg: 'calc(100vh - 250px)' }, // desktop: fills the window below the stat cards
        minHeight: { lg: 480 },
        borderRadius: '15px',
        border: '1px solid',
        borderColor: 'planx.panelBorder',
        bgcolor: 'planx.panelBg',
        overflow: 'hidden',
      }}
    >
      {/* Month calendar + today's appointments */}
      <Box
        sx={{
          width: { xs: 'auto', lg: 300 },
          flexShrink: 0,
          px: { xs: 2, sm: 3, lg: '18px' },
          py: 3,
          // Phone: stacked. Tablet: side by side. Desktop: stacked in the left column
          display: { xs: 'flex', sm: 'grid', lg: 'flex' },
          flexDirection: 'column',
          gridTemplateColumns: '1fr 1fr',
          gap: 4,
          overflowY: { lg: 'auto' },
        }}
      >
        <MiniCalendar />
        <TodayEvents />
      </Box>

      {/* Week view (shown first below 1200px) */}
      <Box
        sx={{
          order: { xs: -1, lg: 0 },
          flex: { xs: 'none', lg: 1 },
          height: { xs: 560, sm: 640, lg: 'auto' },
          minWidth: 0,
          // Shares the outer border: top/left/right when stacked, top/right/bottom on desktop
          m: { xs: '-1px -1px 0', lg: '-1px -1px -1px 0' },
          borderRadius: '15px',
          border: '1px solid',
          borderColor: 'planx.panelBorder',
          bgcolor: 'planx.pageBg',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
        }}
      >
        <WeekView />
      </Box>
    </Box>
  );
}
