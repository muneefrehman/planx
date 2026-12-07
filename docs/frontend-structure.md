# Frontend structure

React + TypeScript (strict), Vite, MUI, React Router, TanStack Query.
UI language: German (text written directly in components).

## Folders

| Folder                    | Contains                                                       |
| ------------------------- | -------------------------------------------------------------- |
| `src/app/`                | App-wide setup: providers, theme, router                       |
| `src/pages/`              | One component per route. Thin: composes features, little logic |
| `src/features/<feature>/` | Everything for one feature (mirrors the backend modules)       |
| `src/components/`         | Shared UI used by 2+ features (layout, dialogs, …)             |
| `src/lib/`                | API client, utilities                                          |
| `src/hooks/`              | Shared hooks                                                   |

## Layout of a feature

```
features/<feature>/
├── index.ts        # PUBLIC API: the only file other features may import from
├── api/            # API calls + TanStack Query hooks (useEvents, useCreateEvent…)
├── components/     # components used only by this feature
├── hooks/          # hooks used only by this feature
└── types.ts        # TypeScript types for this feature
```

## Rules

1. Other features import only from `features/<x>/index.ts`, never from inner files.
2. Used by one feature → lives in that feature. Used by 2+ → moves to `components/`, `hooks/` or `lib/`.
3. Use the `@/` import alias instead of long relative paths.
4. All server data goes through TanStack Query hooks in the feature's `api/` folder.
5. Dates: show in German format (`dd.MM.yyyy`, 24h, week starts Monday); the API sends UTC.
