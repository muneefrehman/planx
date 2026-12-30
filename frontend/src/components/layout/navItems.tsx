import type { ReactNode } from 'react';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import CalendarMonthRoundedIcon from '@mui/icons-material/CalendarMonthRounded';
import NoteAddRoundedIcon from '@mui/icons-material/NoteAddRounded';
import PersonAddAlt1RoundedIcon from '@mui/icons-material/PersonAddAlt1Rounded';
import DescriptionRoundedIcon from '@mui/icons-material/DescriptionRounded';
import ContentPasteSearchRoundedIcon from '@mui/icons-material/ContentPasteSearchRounded';
import OutboxRoundedIcon from '@mui/icons-material/OutboxRounded';
import SettingsRoundedIcon from '@mui/icons-material/SettingsRounded';
import BusinessRoundedIcon from '@mui/icons-material/BusinessRounded';
import { paths } from '@/app/paths';

export interface NavItemData {
  id: string;
  label: string;
  icon: ReactNode;
  path: string;
}

export const mainItems: NavItemData[] = [
  { id: 'home', label: 'Dashboard', icon: <HomeRoundedIcon />, path: paths.home },
  { id: 'calendar', label: 'Kalender', icon: <CalendarMonthRoundedIcon />, path: paths.calendar },
  { id: 'massnahmen', label: 'Maßnahmen', icon: <NoteAddRoundedIcon />, path: paths.massnahmen },
  {
    id: 'teilnehmer',
    label: 'Teilnehmer',
    icon: <PersonAddAlt1RoundedIcon />,
    path: paths.teilnehmer,
  },
  { id: 'dokumente', label: 'Dokumente', icon: <DescriptionRoundedIcon />, path: paths.dokumente },
  {
    id: 'pruefung',
    label: 'Prüfung',
    icon: <ContentPasteSearchRoundedIcon />,
    path: paths.pruefung,
  },
  { id: 'upload', label: 'Upload', icon: <OutboxRoundedIcon />, path: paths.upload },
];

/** Only for the PlanX team. */
export const superAdminItems: NavItemData[] = [
  {
    id: 'organisationen',
    label: 'Organisationen',
    icon: <BusinessRoundedIcon />,
    path: paths.organisationen,
  },
];

export const bottomItems: NavItemData[] = [
  { id: 'settings', label: 'Einstellungen', icon: <SettingsRoundedIcon />, path: paths.settings },
];

const allItems = [...mainItems, ...superAdminItems, ...bottomItems];

// Which menu item belongs to the current URL?
// "/teilnehmer" and later "/teilnehmer/123" both highlight "teilnehmer".
export function getNavIdForPath(pathname: string): string {
  const match = allItems.find((item) =>
    item.path === '/'
      ? pathname === '/'
      : pathname === item.path || pathname.startsWith(`${item.path}/`),
  );
  return match?.id ?? '';
}

// Which URL does a menu item open?
export function getPathForNavId(id: string): string {
  return allItems.find((item) => item.id === id)?.path ?? paths.home;
}
