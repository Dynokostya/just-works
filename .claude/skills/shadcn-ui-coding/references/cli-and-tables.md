# shadcn/ui CLI and decision tables

Reference for the shadcn-ui-coding skill.

## CLI commands

```bash
npx shadcn@latest init                    # initialize the project, creates components.json
npx shadcn@latest init -b radix           # choose the primitive library: base (default), radix, aria, ui-sdk
npx shadcn@latest init --pointer          # add cursor-pointer to buttons (--no-pointer to skip)
npx shadcn@latest add button              # add a component
npx shadcn@latest add button --diff       # show differences from upstream
npx shadcn@latest add button --dry-run    # preview changes without writing files
npx shadcn@latest search @shadcn -q card  # search registries
npx shadcn@latest view <item>             # preview a registry item before installing
npx shadcn@latest docs <component>        # links to a component's docs, examples, and API reference
npx shadcn@latest info                    # project info (add --json for scripts)
npx shadcn@latest apply <preset>          # apply a preset (add --only theme or --only font for a part)
npx shadcn@latest migrate radix           # run a migration: cn, icons, base-color, radix, rtl
npx shadcn@latest eject                   # copy shadcn/tailwind.css into the global CSS and drop the shadcn dependency (irreversible)
npx shadcn@latest build                   # build your own registry JSON
```

`create` is an alias for `init`.

## components.json

| Field | Effect |
|---|---|
| `style` | Prefix names the primitive library (`radix-*`, `base-*`, `aria-*`, `ui-sdk-*`); legacy `new-york` is Radix. Fixed at initialization. `"default"` is deprecated. |
| `rsc` | `true` adds `"use client"` to components that need it |
| `aliases.components` | Import path prefix (for example `@/components`) |
| `aliases.utils` | Import path of the utility file (for example `@/lib/utils`). In new projects it only re-exports `cn` from the `cn` package, which generated components import directly. |

## Migrations

| Old | New |
|---|---|
| `tailwindcss-animate` | `tw-animate-css` |
| Individual `@radix-ui/react-*` packages | Unified `radix-ui` package (`npx shadcn@latest migrate radix`) |

## Data table configuration

TanStack Table 9 bundles only what the `features` object lists. Version 8 has every feature built in and takes the row models as options.

| Column feature | Version 9: in `tableFeatures({ ... })` | Version 8: in `useReactTable({ ... })` |
|---|---|---|
| `enableSorting` | `rowSortingFeature`, `sortedRowModel: createSortedRowModel()`, `sortFns` | `getSortedRowModel: getSortedRowModel()` |
| `enableColumnFilter` | `columnFilteringFeature`, `filteredRowModel: createFilteredRowModel()`, `filterFns` | `getFilteredRowModel: getFilteredRowModel()` |
| Pagination | `rowPaginationFeature`, `paginatedRowModel: createPaginatedRowModel()` | `getPaginationRowModel: getPaginationRowModel()` |
| Selection column | `rowSelectionFeature`, or `row.toggleSelected` does not exist | nothing |

For version 9:

```ts
// module level, shared by columns.tsx and data-table.tsx
export const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
  sortFns: { text: sortFn_text, alphanumeric: sortFn_alphanumeric },
  columnFilteringFeature,
  filteredRowModel: createFilteredRowModel(),
  filterFns: { includesString: filterFn_includesString },
  rowSelectionFeature,
});
```

- Pass it to `useTable({ features, columns, data })`, and pass `typeof features` as the first type argument: `ColumnDef<typeof features, Row>`, `createColumnHelper<typeof features, Row>()`.
- Register every sort and filter function that the columns need, including the ones the default `"auto"` picks. A filter without its function keeps all rows, and text without its sort function sorts case-sensitively. Both only log a warning, in development.
- Full example: https://ui.shadcn.com/docs/components/data-table

## Overlay selection

| Need | Component | Key trait |
|---|---|---|
| Confirm a destructive action | AlertDialog | Blocks interaction, requires an explicit response |
| Form or complex content | Dialog | Focus-trapped modal |
| Side panel (filters, nav, detail) | Sheet | Slides from an edge |
| Mobile bottom panel | Drawer | Touch-friendly, swipe to dismiss |
| Anchored, lightweight | Popover | Positioned to the trigger, no overlay |
| Brief hint | Tooltip | Hover/focus only, no interactive content |
| Rich preview on hover | HoverCard | Delayed, supports interactive content |
| Action list from a trigger | DropdownMenu | Click to open, keyboard-navigable |
| Action list from right-click | ContextMenu | Same API as DropdownMenu |

## Selection component

| Need | Component |
|---|---|
| Fixed list, fewer than 10 items | Select |
| Searchable list | Combobox (`npx shadcn@latest add combobox`) |
| Searchable with groups or actions | Command (standalone) |
| Multi-select from a small set | ToggleGroup |
