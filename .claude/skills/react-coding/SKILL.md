---
name: react-coding
description: Apply when writing or editing React (.tsx/.jsx) files. Behavioral corrections for hooks, state management, component structure, memoization, security, and common antipatterns.
---

# React Coding

Project conventions override these defaults. Read 2-3 nearby components, `package.json` (React version, compiler), `tsconfig.json`, and the framework config (Next.js, React Router, Vite) before writing.

## Never rules

- **Never use `useEffect` for derived state.** Compute the value during render; effect plus `setState` adds a render cycle.
- **Never mutate state.** React compares by reference. Use spread, `structuredClone`, or non-mutating methods such as `.toSorted()` (not `.sort()`).
- **Never add `"use client"` by default.** In the Next.js App Router, components are Server Components unless marked. Add it only for hooks, event handlers, or browser APIs, and place the boundary as low in the tree as possible.
- **Never use `forwardRef` in React 19+ code.** `ref` is a regular prop. React 18 still requires `forwardRef`.
- **Never define a component inside another component.** It gets a new identity every render and loses all state.
- **Never suppress `react-hooks/exhaustive-deps`.** It hides stale closures. Fix the code: extract functions, use updater functions, or move objects inside the effect. Read a value that must not re-run the effect in a `useEffectEvent` callback (19.2+); a value that should re-run it stays a dependency.
- **Never mirror props in state.** `useState(prop)` ignores later prop changes. Use the prop directly, or name it `initialX` to signal intent.
- **Never use `dangerouslySetInnerHTML` without sanitizing** (DOMPurify or similar).
- **Never render `React.lazy` components without `<Suspense>`** and an error boundary (`react-error-boundary`, or a class component).

## Effects

Before writing `useEffect`, walk this list:

1. Can the value be computed from props or state? Compute it during render.
2. Is it a response to a user event? Put it in the event handler, not in an effect keyed to a state flag.
3. Does state need to reset when a prop changes? Use `key` on the component (`<Profile key={userId} />`), not an effect.
4. Is it synchronization with an external system (DOM, network subscription, third-party widget)? That is a valid effect; return cleanup.
5. Is it data fetching? Prefer framework data fetching or TanStack Query. In a raw effect, abort on cleanup, check `r.ok` because `fetch` does not reject on a 404 or 500, validate the JSON, and capture errors in state (a rethrow inside `.catch` becomes an unhandled rejection).

```tsx
useEffect(() => {
  const controller = new AbortController();
  fetch(`/api/users/${userId}`, { signal: controller.signal })
    .then(r => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .then(data => setUser(userSchema.parse(data)))
    .catch(e => { if (e.name !== "AbortError") setError(e); });
  return () => controller.abort();
}, [userId]);
```

## Memoization

New code does not need manual `useMemo`, `useCallback`, or `React.memo` when React Compiler is enabled (it supports React 17-19; check the build config). Do not strip memoization from existing code: removing it can change compiler output. Keep `useMemo`/`useCallback` where precise control matters, such as a memoized value used as an effect dependency.

Some libraries break under memoization because a function keeps its identity while its result changes. Read react-hook-form values with `useWatch`, not `watch()`. TanStack Table supports the compiler from version 9 on; a nested component that receives only a `row` or `column` needs `Subscribe`.

Without the compiler, memoize only at measured bottlenecks.

## Hooks

- Call hooks only at the top level of components and custom hooks, before any early return and never in `try`/`catch`.
- `use()` (React 19) is the exception: it can be called conditionally, but not depending on whether the promise has settled. Read a promise with `await` in a Server Component, and with `use(promise)` under `<Suspense>` and an error boundary in a Client Component. Create that promise outside render (a prop from a Server Component, a route loader, a cache): an uncached `use(fetchUser(id))` makes a new one on every render, so the fallback stays and the request repeats.

## React 19 APIs

- Ref callbacks can return a cleanup function: `ref={(node) => { attach(node); return () => detach(node); }}`.
- `<ThemeContext value="dark">` replaces `<ThemeContext.Provider>`. Since 19.3 a Server Component can render a context from a `"use client"` module without a wrapper component.
- `<Activity mode="hidden">` (19.2+) hides UI but keeps its state, and cleans up its effects while hidden.
- `use(browser())` (19.3+, `browser` from `react-dom`) under `<Suspense>` renders a component only in the browser, which replaces a `mounted` flag set in an effect.
- `<ViewTransition>` (19.3+) animates elements that enter, leave, or change in a Transition. A `ref` on `<Fragment>` (19.3+) reaches child DOM nodes without a wrapper element.
- Forms: pass an async function to `<form action={fn}>`; use `useActionState` for state and pending, `useFormStatus` in descendants, and `useOptimistic` for optimistic UI. Do not hand-roll `isSubmitting` state.

```tsx
const [error, submitAction, isPending] = useActionState(
  async (_: unknown, formData: FormData) => {
    const name = formData.get("name");
    if (typeof name !== "string" || name === "") return "Name is required";
    const result = await updateName(name);
    return result.error ?? null;
  },
  null,
);
```

## Component typing

Use plain function declarations with an explicit props interface, not `React.FC`. Model impossible prop combinations with discriminated unions (`{ variant: "link"; href: string; onClick?: never } | { variant: "button"; onClick: () => void; href?: never }`).
