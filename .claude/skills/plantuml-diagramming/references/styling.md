# Styling

## Modern `<style>` blocks (preferred)

Use CSS-like `<style>` blocks instead of legacy `skinparam`. Place the style block immediately after `@startuml`:

```plantuml
@startuml
title Styled Sequence Diagram

<style>
    sequenceDiagram {
        actor {
            BackgroundColor #E8F5E9
            LineColor #2E7D32
        }
        participant {
            BackgroundColor #E3F2FD
            LineColor #1565C0
        }
        arrow {
            LineColor #333333
        }
        note {
            BackgroundColor #FFF9C4
            LineColor #F9A825
        }
    }
</style>

actor Customer
participant "Order Service" as OS
...
@enduml
```

Borders are set with `LineColor`. `BorderColor` is the `skinparam` name; inside `<style>` it is ignored without an error.

## Built-in themes

PlantUML ships with themes. Use `!theme` to apply one:

```plantuml
@startuml
!theme cerulean
title Themed Diagram
...
@enduml
```

Common themes: `cerulean`, `plain`, `sketchy-outline`, `aws-orange`, `mars`, `minty`. Preview themes before committing to one.

## Color formats

- Named colors: `Red`, `LightBlue`, `DarkGreen`
- Hex: `#FF5733`, `#2196F3`
- Gradients: `#White-LightBlue` (top to bottom), `#White|LightBlue` (left to right), `#White/LightBlue` (diagonal). Only the first color takes a `#`.

## Layout direction

Default is top-to-bottom. For wide diagrams with many horizontal relationships:

```plantuml
left to right direction
```

Add this immediately after `@startuml` (before any elements).
