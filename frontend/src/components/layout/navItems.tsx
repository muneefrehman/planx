import type { ReactNode } from 'react';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import CalendarMonthRoundedIcon from '@mui/icons-material/CalendarMonthRounded';
import NoteAddRoundedIcon from '@mui/icons-material/NoteAddRounded';
import PersonAddAlt1RoundedIcon from '@mui/icons-material/PersonAddAlt1Rounded';
import DescriptionRoundedIcon from '@mui/icons-material/DescriptionRounded';
import ContentPasteSearchRoundedIcon from '@mui/icons-material/ContentPasteSearchRounded';
import OutboxRoundedIcon from '@mui/icons-material/OutboxRounded';
import SettingsRoundedIcon from '@mui/icons-material/SettingsRounded';

export interface NavItemData {
  id: string;
  label: string;
  icon: ReactNode;
}

export const mainItems: NavItemData[] = [
  { id: 'home', label: 'Dashboard', icon: <HomeRoundedIcon /> },
  { id: 'calendar', label: 'Kalender', icon: <CalendarMonthRoundedIcon /> },
  { id: 'massnahmen', label: 'Massnahmen', icon: <NoteAddRoundedIcon /> },
  { id: 'teilnehmer', label: 'Teilnehmer', icon: <PersonAddAlt1RoundedIcon /> },
  { id: 'dokumente', label: 'Dokumente', icon: <DescriptionRoundedIcon /> },
  { id: 'pruefung', label: 'Prüfung', icon: <ContentPasteSearchRoundedIcon /> },
  { id: 'upload', label: 'Upload', icon: <OutboxRoundedIcon /> },
];

export const bottomItems: NavItemData[] = [
  { id: 'settings', label: 'Einstellungen', icon: <SettingsRoundedIcon /> },
];
