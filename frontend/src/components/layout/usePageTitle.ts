import { useMatches } from 'react-router';

// Extra information a route can carry (set with `handle` in router.tsx)
export interface RouteHandle {
  title?: string;
}

// Title of the current page, taken from the deepest matching route that has one.
export function usePageTitle(): string {
  const matches = useMatches();
  for (let i = matches.length - 1; i >= 0; i--) {
    const title = (matches[i].handle as RouteHandle | undefined)?.title;
    if (title) {
      return title;
    }
  }
  return 'PlanX';
}
