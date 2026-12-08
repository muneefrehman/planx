import type { ReactNode } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';

// Desktop sizes: about 75% of Figma. `xs` = compact card (below 1200px), `lg` = desktop
const size = {
  cardHeight: 120,
  padding: 22,
  compactPadding: 16,
  radius: 15,
  iconBox: { xs: 44, lg: 64 },
  iconBoxRadius: { xs: '10px', lg: '12px' },
  icon: { xs: 28, lg: 40 },
  title: { xs: 14, lg: 16 },
  value: { xs: 26, lg: 30 },
  pillWidth: { xs: 72, lg: 80 },
  pillHeight: 22,
  pillText: 11,
};

export interface StatCardProps {
  title: string;
  value: number | string;
  icon: ReactNode;
  actionLabel: string;
  onAction?: () => void;
}

export default function StatCard({ title, value, icon, actionLabel, onAction }: StatCardProps) {
  return (
    <Box
      sx={(theme) => {
        const planx = (theme.vars || theme).palette.planx;
        return {
          // Compact: a grid with [icon | pill] on top and [title + number] below
          // Desktop: one row, as in the design
          display: { xs: 'grid', lg: 'flex' },
          gridTemplateColumns: 'auto 1fr',
          gridTemplateAreas: '"icon pill" "text text"',
          gap: { xs: '14px 8px', lg: 2.5 },
          alignItems: { xs: 'start', lg: 'center' },
          height: { xs: 'auto', lg: size.cardHeight },
          p: { xs: `${size.compactPadding}px`, lg: `0 ${size.padding}px` },
          borderRadius: `${size.radius}px`,
          border: `1px solid ${planx.cardBorder}`,
          background: planx.cardGradient,
        };
      }}
    >
      {/* Icon square */}
      <Box
        sx={(theme) => {
          const planx = (theme.vars || theme).palette.planx;
          return {
            gridArea: 'icon',
            width: size.iconBox,
            height: size.iconBox,
            flexShrink: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderRadius: size.iconBoxRadius,
            bgcolor: planx.iconBoxBg,
            boxShadow: planx.iconBoxShadow,
            color: planx.textPrimary,
            '& svg': { fontSize: size.icon },
          };
        }}
      >
        {icon}
      </Box>

      {/* Desktop: title + number left, pill right, bottoms aligned.
          Compact: `display: contents` lets the two children join the card's grid directly */}
      <Box
        sx={{
          display: { xs: 'contents', lg: 'flex' },
          flex: 1,
          minWidth: 0,
          alignItems: 'flex-end',
          justifyContent: 'space-between',
          gap: 2,
        }}
      >
        <Box sx={{ gridArea: 'text', minWidth: 0 }}>
          <Typography
            sx={{
              fontSize: size.title,
              fontWeight: 400,
              lineHeight: 1.3,
              color: 'planx.textPrimary',
              mb: 0.75,
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {title}
          </Typography>
          <Typography
            sx={{
              fontSize: size.value,
              fontWeight: 400,
              lineHeight: 1,
              color: 'planx.textPrimary',
            }}
          >
            {value}
          </Typography>
        </Box>

        {/* Glass pill */}
        <ButtonBase
          onClick={onAction}
          sx={(theme) => {
            const planx = (theme.vars || theme).palette.planx;
            return {
              gridArea: 'pill',
              justifySelf: 'end',
              flexShrink: 0,
              width: size.pillWidth,
              height: size.pillHeight,
              mr: { xs: 0, lg: '10px' },
              borderRadius: 999,
              fontFamily: 'inherit',
              fontSize: size.pillText,
              fontWeight: 400,
              color: planx.textPrimary,
              background: planx.pillBg,
              backdropFilter: 'blur(4px)',
              boxShadow: planx.pillHighlight,
              transition: 'box-shadow 0.15s',
              '&:hover': {
                boxShadow: `${planx.pillHighlight}, 0 0 0 1px ${planx.pillBorder}`,
              },
            };
          }}
        >
          {actionLabel}
        </ButtonBase>
      </Box>
    </Box>
  );
}
