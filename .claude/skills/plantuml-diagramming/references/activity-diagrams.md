# Activity Diagrams

Use for business processes, workflows, and decision flows. Swimlane partitions make it clear who is responsible for each step.

## Contents

- Basic flow
- Swimlanes with partitions
- Coloring activity steps with stereotypes

## Basic flow

```plantuml
@startuml
title Order Processing Workflow

start

:Customer submits order;

if (Payment valid?) then (yes)
    :Charge payment method;
    if (Inventory available?) then (yes)
        fork
            :Reserve inventory;
        fork again
            :Send confirmation email;
        end fork
        :Ship order;
    else (no)
        :Notify customer of backorder;
        :Add to waitlist;
    endif
else (no)
    :Reject order;
    :Notify customer;
    stop
endif

:Update order status to "Complete";

stop

@enduml
```

## Swimlanes with partitions

```plantuml
@startuml
title Support Ticket Resolution

|Customer|
start
:Submit support ticket;

|Support Agent|
:Review ticket;
if (Can resolve immediately?) then (yes)
    :Provide solution;
else (no)
    |Engineering|
    :Investigate issue;
    :Implement fix;
    |Support Agent|
    :Communicate resolution;
endif

|Customer|
:Confirm resolution;
stop

@enduml
```

**Key syntax:** `start`/`stop`, `:action;`, `if (condition?) then (yes) else (no) endif`, `fork`/`fork again`/`end fork`, `|Swimlane|`, floating notes with `floating note right: text`. `elseif` always requires `then` — omitting it causes syntax errors downstream.

## Coloring activity steps with stereotypes

To highlight specific paths (e.g., desired flow, error paths, regeneration vs new), give the steps **stereotypes** and color the stereotypes in a `<style>` block. Do NOT put a color on a step itself: `:Step; #CCFFCC` is a syntax error, and in `#CCFFCC:Step;` current PlantUML versions ignore the color and print a deprecation message into the diagram.

```plantuml
@startuml
<style>
activityDiagram {
  activity {
    BackgroundColor #F5F5F5
    LineColor #333333
  }
  .desired {
    BackgroundColor #E3F2E7
    LineColor #7BAA87
    FontColor #000000
  }
  .error {
    BackgroundColor #FDE2E2
    LineColor #C77C7C
    FontColor #000000
  }
}
</style>

title Example Flow

start
:Normal step;
:Desired step; <<desired>>
:Error step; <<error>>
stop

legend right
  |= Color |= Meaning |
  |<#E3F2E7>| Desired flow |
  |<#FDE2E2>| Error path |
endlegend
@enduml
```

**Rules:**
- Define stereotype colors as `.stereotype {}` rules inside `activityDiagram {}` in the `<style>` block at the top
- Apply with `<<stereotype>>` after the `;`, at the end of the activity line
- Use a color legend table to explain meanings
- Common stereotypes: `<<desired>>`, `<<error>>`, `<<regen>>`, `<<newgen>>`, `<<fallback>>`
