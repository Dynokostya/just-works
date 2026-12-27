#!/usr/bin/env bash
# Fixture for case T10: sources for a short report on three months of bug reports. No NOTES.md yet.
set -euo pipefail
mkdir -p sources docs

cat > sources/bug-stats.md <<'EOF'
# Bug reports, July to September

| Month | New reports | Closed | Reopened | Median days to fix |
|---|---|---|---|---|
| July | 42 | 38 | 3 | 4 |
| August | 57 | 41 | 9 | 6 |
| September | 49 | 52 | 4 | 5 |

- 61 of the 148 new reports came from customers through the support form; the rest from engineers and support staff.
- 23 reports were duplicates.
- The export feature had 19 reports, more than any other feature; 7 of them were reopened at least once.
- August had two releases with no staging time because staging was down for nine days.
EOF

cat > sources/retro-notes.md <<'EOF'
# Retro notes, end of September

- The August spike matches the nine days without staging. Most reopened bugs in August were fixes that went straight to production.
- Export bugs keep coming back because the export code has almost no tests.
- Support says customers do not hear back for days when a report needs more information.
- Ideas raised: a test sprint for export; a staging status check before each release; an automatic reply when a report is labeled "Needs info".
- Nobody owns the export feature since its author left in June.
EOF
