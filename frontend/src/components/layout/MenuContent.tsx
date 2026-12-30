import { useAuth } from '@/features/auth';
import Stack from '@mui/material/Stack';
import Box from '@mui/material/Box';
import ButtonBase from '@mui/material/ButtonBase';
import Tooltip from '@mui/material/Tooltip';
import { mainItems, superAdminItems, bottomItems } from './navItems';
import type { NavItemData } from './navItems';

const ICON_SIZE = 22;
const BUTTON_SIZE = 44;

interface NavItemProps {
  item: NavItemData;
  selected: boolean;
  onClick: () => void;
}

function NavItem({ item, selected, onClick }: NavItemProps) {
  return (
    <Tooltip title={item.label} placement="right">
      <ButtonBase
        onClick={onClick}
        aria-label={item.label}
        aria-current={selected ? 'page' : undefined}
        sx={{
          width: BUTTON_SIZE,
          height: BUTTON_SIZE,
          borderRadius: '10px',
          color: 'planx.textPrimary',
          bgcolor: selected ? 'planx.navSelectedBg' : 'transparent',
          transition: 'background-color 0.15s',
          '&:hover': {
            bgcolor: selected ? 'planx.navSelectedBg' : 'planx.navHoverBg',
          },
          '& svg': { fontSize: ICON_SIZE },
        }}
      >
        {item.icon}
      </ButtonBase>
    </Tooltip>
  );
}

interface MenuContentProps {
  selected: string;
  onSelect: (id: string) => void;
}

export default function MenuContent({ selected, onSelect }: MenuContentProps) {
  const { user } = useAuth();
  const renderItems = (items: NavItemData[]) =>
    items.map((item) => (
      <NavItem
        key={item.id}
        item={item}
        selected={selected === item.id}
        onClick={() => onSelect(item.id)}
      />
    ));

  return (
    <Stack
      sx={{
        flexGrow: 1,
        width: '100%',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}
    >
      <Stack spacing={2} sx={{ alignItems: 'center' }}>
        {renderItems(mainItems)}
        <Box role="separator" sx={{ width: 43, height: '1px', bgcolor: 'planx.navDivider' }} />
        {user?.superAdmin && renderItems(superAdminItems)}
      </Stack>
      <Stack sx={{ alignItems: 'center' }}>{renderItems(bottomItems)}</Stack>
    </Stack>
  );
}
