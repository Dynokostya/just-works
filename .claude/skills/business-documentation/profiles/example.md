# Example profile: Harbor

Harbor is an invented account-management web app. This profile shows the shape of an app profile: `profiles/example.cjs` implements the login and navigation below, and this file holds what the code cannot say. Write each real app's profile in the project, as `docs/walkthroughs/profiles/<app>.md` and `<app>.cjs`, following these two files.

## Starting the app

The local stack serves the app on http://localhost:3000. Check that it runs, and start it with the project's own dev command, for example `npm run dev`, as the project's README or AGENTS.md describes.

The local test user `demo` / `demo` with the role **Admin** sees every tab and every admin control, including *Sync CRM now*. Name the role the screenshots need in the brief, because other roles see fewer tabs.

## Navigation

| Screen | How `example.cjs` reaches it |
|---|---|
| An account's tabs (Overview, Contracts, Pipeline, …) | `openAccountTab(page, accountId, tab)`; tab ids include `overview` and `contracts` |
| Reports | `openReport(page, 'revenue' \| 'renewals' \| 'pipeline')` |
| Edit account window | `editAccount(page, accountId)` |

Account ids come from the `accounts` table.

## Things to know before capturing

- The app scrolls inside its own container, not the page. Use a tall viewport, and `scrollTo` with a negative `offset` to bring a section to the top with room above it for markers.
- Opening an account's **Contracts** tab copies the CRM's renewal date into the account. This changes the database you capture from, so record which accounts you opened under Capture side effects.
- The Renewals report loads slowly: wait for its table (`th:has-text("Renewal date")`) rather than a fixed delay.
- Some tables render hidden copies of their rows; when you look up a row by text, keep the match whose box has a height.
- Column choices in the reports live in the browser's local storage, so set them in the capture script on each run.
- Client logos come from an external service and may not load locally; that leaves a blank square, not an error.
