---
name: swift-coding
description: Apply when writing or editing Swift (.swift) files. Behavioral corrections for error handling, concurrency, memory management, type safety, protocol-oriented design, security defaults, and common antipatterns.
---

# Swift Coding

Project conventions override these defaults. Read 2-3 nearby files first, and check the project's own target: `Package.swift` or the `.xcodeproj` for Swift version, language mode, platform targets, and the concurrency build settings (strict concurrency level, default actor isolation, `NonisolatedNonsendingByDefault`, which Xcode turns on through `SWIFT_APPROACHABLE_CONCURRENCY`). Do not assume a concurrency default the project has not set.

## Never rules

- **Never force unwrap (`!`) or `try!` outside tests**, `@IBOutlet`, and provable programmer errors (a hard-coded URL literal) with an explaining comment.
- **Never use a bare `catch { }` that swallows the error.** Catch specific types, or log and rethrow.
- **Never keep mutable global or static state.** Use actors, `@MainActor`, or dependency injection. Swift 6 language mode reports it as an error, except in modules whose default isolation is `MainActor`, where the main actor already protects it.
- **Never block `@MainActor`.** No `Thread.sleep()`, synchronous network calls, or heavy computation on the main actor. Making a function `async` is not enough: with `NonisolatedNonsendingByDefault`, a nonisolated `async` function runs on its caller's actor. Mark heavy work `@concurrent` (Swift 6.2) to run it off the actor.
- **Never `print()` in production code.** Use `os.Logger`: it is filterable, structured, and searchable in Console.app.
- **Never generate key material by hand.** Use CryptoKit (`SymmetricKey(size:)`) or `SecRandomCopyBytes` for keys, tokens, and session IDs. `SystemRandomNumberGenerator` and `Int.random(in:)` are fine for general use.
- **Never use `Any` or `AnyObject` where a protocol or generic works.** Prefer generics, `some`, or `any` with a specific protocol.
- **Default to `struct`.** Use `class` only for reference semantics, identity, inheritance, or Objective-C interop.

## Closure capture and memory

Use `[weak self]` (or `[unowned self]` when the closure cannot outlive `self`) only when a retain cycle is possible: `self` stores the closure (directly or through an object it owns) and the closure uses `self`. Typical cases are closures kept in properties, long-lived callbacks and observers, and `Task` loops that never finish. Do not add it to non-escaping closures, one-shot `Task { }` bodies, `TaskGroup` child tasks, or closures `self` does not retain; it only adds optional unwrapping. After a weak capture, unwrap with `guard let self else { return }` before doing work. A capture list such as `[currentCount]` snapshots a value at closure creation. Delegates are `weak var` with an `AnyObject` protocol. (Source: The Swift Programming Language, "Automatic Reference Counting", strong reference cycles for closures.)

## Error handling

Propagate with `throws` through internal layers and handle at the outermost boundary that can act on it. Use `Result` only to store an outcome, cross a non-throwing boundary, or wrap a callback API that cannot be made `async`. Use typed throws (`throws(ValidationError)`, Swift 6) when callers should handle a specific error type without erasure.

## Concurrency

- Prefer structured concurrency (`async let`, `TaskGroup`) for work scoped to a function; child tasks are cancelled with their parent. Use unstructured `Task { }` only for fire-and-forget work or to bridge from synchronous code, and handle errors inside it: an error that leaves an unused `Task` is lost, and Swift 6.4 warns about it.
- `Sendable` is required across actor boundaries. Non-public structs and enums with `Sendable` members conform automatically; a `final class` needs only `let` properties. Keep mutable state in a `Mutex` from `Synchronization` (iOS 18, macOS 15), so that the compiler still checks the class; on older targets, use `@unchecked Sendable` with a lock. Use `sending` parameters (Swift 6.0+) to hand a non-`Sendable` value across an isolation boundary once.
- `some` returns one hidden concrete type and keeps optimizations. Reserve `any` for heterogeneous collections and genuinely dynamic dispatch.

## Data modeling and SwiftUI

Use `Codable` structs (declared `Sendable`) for API payloads, enums with associated values for fixed state sets, and `@Observable` classes for SwiftUI state. `@Observable` (iOS 17, macOS 14) replaces `ObservableObject` plus `@Published`, and views re-render only for properties they read; pair it with `@MainActor` when the model is UI-bound.

## Pattern matching

Add `@unknown default` when switching over a nonfrozen enum (from Apple frameworks, the standard library, C, a module built with library evolution, or a package that marks it `@nonexhaustive`), so the compiler warns when a new case ships. Switch over other enums without a default, so a new case is a compile error.

## Testing

Use Swift Testing (`@Test`, `#expect`, `#require`, `@Suite`, `arguments:` for parameterized tests) for new tests; use XCTest for UI tests and projects standardized on it. Report a test that would still pass if the code under test returned `nil`, because it checks nothing. Rewrite it when the task covers that test, and do not delete tests the task did not ask about.

## Concurrency migration (Swift 6)

Enable strict concurrency incrementally: `-strict-concurrency=targeted`, then `complete`, then Swift 6 language mode. Fix bottom-up, starting with leaf modules; mark cross-isolation closures `@Sendable`. Use `nonisolated` on actor members that touch only immutable or `Sendable` state.
