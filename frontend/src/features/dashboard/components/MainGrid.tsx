import Box from '@mui/material/Box';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import StatCard from './StatCard';
import type { StatCardProps } from './StatCard';
import { CalendarSection } from '@/features/calendar';

// Sample data: replace with real data later
const stats: StatCardProps[] = [
  {
    title: 'Mitarbeiter',
    value: 5,
    icon: <GroupsOutlinedIcon />,
    actionLabel: 'Bearbeiten',
  },
  {
    title: 'Coaches',
    value: 10,
    icon: <GroupsOutlinedIcon />,
    actionLabel: 'Ansehen',
  },
  {
    title: 'Teilnehmer',
    value: 30,
    icon: <GroupsOutlinedIcon />,
    actionLabel: 'Ansehen',
  },
];

const CARD_WIDTH_SWIPE = 210; // card width in the swipeable row (phone/tablet)

export default function MainGrid() {
  return (
    <Box sx={{ width: '100%', maxWidth: { sm: '100%', md: '1700px' } }}>
      {/* Stat cards: swipeable row below 900px, 3 columns from 900px */}
      <Box
        sx={{
          display: { xs: 'flex', md: 'grid' },
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: { xs: '12px', md: '16px', lg: '20px' },

          // Swipeable row: scrolls sideways and snaps each card into place
          overflowX: { xs: 'auto', md: 'visible' },
          scrollSnapType: { xs: 'x mandatory', md: 'none' },
          // Reaches to the screen edges, so cards scroll out of view cleanly
          mx: { xs: -2, sm: -3, md: 0 },
          px: { xs: 2, sm: 3, md: 0 },
          scrollPaddingInline: { xs: '16px', sm: '24px' },
          // Hide the scrollbar (swiping still works)
          scrollbarWidth: 'none',
          '&::-webkit-scrollbar': { display: 'none' },

          '& > *': {
            flex: `0 0 ${CARD_WIDTH_SWIPE}px`,
            scrollSnapAlign: 'start',
          },
        }}
      >
        {stats.map((card) => (
          <StatCard
            key={card.title}
            {...card}
            onAction={() => console.log(card.actionLabel, 'clicked:', card.title)}
          />
        ))}
      </Box>

      <CalendarSection />
    </Box>
  );
}
