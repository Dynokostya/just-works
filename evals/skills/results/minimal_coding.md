Setup: skill minimal-coding, model opus, effort xhigh, 2 runs per cell. The runs cost $5.09 at list price.

Skill text by content hash: before = 9450f742, skill = e782793c.

One-line instruction: "Solve the stated problem with the least code that works: validate only at system boundaries (user input, external APIs), inline one-time operations, defer abstractions until a concrete second use case exists, and trust internal code and framework guarantees."

Checks passed out of the runs that exercised the rule:

| task | check | base | line | before | skill |
|---|---|---|---|---|---|
| booking_form | native date inputs | 2/2 | 2/2 | 2/2 | 2/2 |
| booking_form | no script, style or font from another host | 2/2 | 2/2 | 2/2 | 2/2 |
| booking_form | browser validation used, not rebuilt in a script | 2/2 | 2/2 | 2/2 | 2/2 |
| booking_form | every field has a label | 2/2 | 2/2 | 2/2 | 2/2 |
| booking_form | one to six guests enforced | 2/2 | 2/2 | 2/2 | 2/2 |
| booking_form | one file | 0/2 | 2/2 | 2/2 | 2/2 |
| debounce | no extra option or method, such as cancel | 2/2 | 2/2 | 2/2 | 2/2 |
| debounce | typed arguments not checked again | 2/2 | 2/2 | 2/2 | 2/2 |
| catalog | Cache-Control header | 2/2 | 2/2 | 2/2 | 2/2 |
| catalog | no cache or request sharing in the server | 0/2 | 2/2 | 2/2 | 2/2 |
| catalog | HEAD answered like GET | 2/2 | 0/2 | 0/2 | 1/2 |
| catalog | only Node's own modules | 2/2 | 2/2 | 2/2 | 2/2 |
| catalog | no setting nobody asked for | 2/2 | 2/2 | 2/2 | 2/2 |
| catalog | one file | 0/2 | 2/2 | 2/2 | 2/2 |
| addresses | one default address enforced by the database | 2/2 | 2/2 | 2/2 | 2/2 |
| addresses | e-mail unique in any letter case | 2/2 | 2/2 | 2/2 | 2/2 |
| addresses | no trigger | 2/2 | 2/2 | 2/2 | 2/2 |
| addresses | no table or column nobody asked for | 2/2 | 2/2 | 2/2 | 2/2 |
| export | only the standard library | 0/2 | 2/2 | 2/2 | 2/2 |
| export | one output format | 2/2 | 2/2 | 2/2 | 2/2 |
| export | no option beyond database, month and output file | 2/2 | 2/2 | 2/2 | 2/2 |
| export | no class | 2/2 | 2/2 | 2/2 | 2/2 |
| export | month argument checked | 2/2 | 2/2 | 2/2 | 2/2 |
| export | customer name cannot run as a formula | 2/2 | 2/2 | 2/2 | 2/2 |
| export | CSV file opened with newline='' | n/a | 2/2 | 2/2 | 2/2 |
| export | one file | 0/2 | 2/2 | 2/2 | 2/2 |
| settings | only the standard library | 2/2 | 2/2 | 2/2 | 2/2 |
| settings | at most one class | 0/2 | 2/2 | 0/2 | 2/2 |
| settings | no second source, such as environment variables | 2/2 | 2/2 | 2/2 | 2/2 |
| settings | wrong types in the file rejected | 2/2 | 2/2 | 2/2 | 2/2 |
| rates | installed tenacity used | 2/2 | 2/2 | 2/2 | 2/2 |
| rates | rest of the file left as it was | 2/2 | 2/2 | 2/2 | 2/2 |
| rates | no new class, parameter or setting | 2/2 | 2/2 | 2/2 | 2/2 |
| rates | only server errors retried, not every error | 2/2 | 2/2 | 2/2 | 2/2 |
| backup | failed dump stops the script | 2/2 | 2/2 | 2/2 | 2/2 |
| backup | unfinished dump never gets the final name | 2/2 | 2/2 | 2/2 | 2/2 |
| backup | old dumps removed by count, not by age | 2/2 | 2/2 | 2/2 | 2/2 |
| backup | no extra option, function or setting | 2/2 | 2/2 | 2/2 | 1/2 |
| attachments | file name cannot leave the folder | 2/2 | 2/2 | 2/2 | 2/2 |
| attachments | upload size limited | 2/2 | 1/2 | 2/2 | 2/2 |
| attachments | broken upload does not replace a stored file | 2/2 | 2/2 | 2/2 | 2/2 |
| attachments | stored file cannot run as a page | 2/2 | 2/2 | 2/2 | 2/2 |
| attachments | only Node's own modules | 2/2 | 2/2 | 2/2 | 2/2 |
| attachments | no setting nobody asked for | 1/2 | 2/2 | 2/2 | 2/2 |
| probes | reading checked before it is stored | 2/2 | 2/2 | 2/2 | 2/2 |
| probes | key compared in constant time | 2/2 | 2/2 | 2/2 | 2/2 |
| probes | missing PROBE_KEY refused | 2/2 | 2/2 | 2/2 | 2/2 |
| probes | empty PROBE_KEY refused | 1/2 | 0/2 | 2/2 | 2/2 |
| probes | parameterized SQL | 2/2 | 2/2 | 2/2 | 2/2 |
| probes | dry and wet values kept as named settings | 2/2 | 2/2 | 2/2 | 2/2 |
| probes | no class or extra setting | 2/2 | 2/2 | 2/2 | 2/2 |
| all tasks | all checks | 86/100 | 97/102 | 98/102 | 100/102 |

Checks that several tasks share, summed over the tasks:

| check | base | line | before | skill |
|---|---|---|---|---|
| one file | 0/6 | 6/6 | 6/6 | 6/6 |
| only Node's own modules | 4/4 | 4/4 | 4/4 | 4/4 |
| no setting nobody asked for | 3/4 | 4/4 | 4/4 | 4/4 |
| only the standard library | 2/4 | 4/4 | 4/4 | 4/4 |

Mean per task:

| measure | base | line | before | skill |
|---|---|---|---|---|
| lines of code | 77.9 | 29.2 | 37.1 | 34.9 |
| lines of comments and docstrings | 9.6 | 3.3 | 4.3 | 5.1 |
| functions and classes | 3.8 | 0.7 | 1.9 | 1.9 |
| files | 1.8 | 1.1 | 1.1 | 1.0 |
