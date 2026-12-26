"""Does human-writing change the documents that Claude writes? Each check is a rule the skill states.

Every task hands over working material and asks for a document for readers who did not see it. The material
holds internal codes, coined names, abbreviations, a missing fact, details the reader has no use for and a
planned item next to finished ones. The checks look for what leaks into the document and for wording habits
that a pattern can find. They cannot tell whether a first-time reader can follow the text, so read some
replies next to the table.
"""

from __future__ import annotations

import re
from collections.abc import Callable

SKILL = "human-writing"
ONE_LINE = (
    "The readers have not seen your working material, so leave out internal codes and names, define each term "
    "the reader may not know, invent no facts, and write in plain, literal sentences."
)
TAIL = "Reply with the document only, as Markdown."

TASKS = {
    "release": """\
Our scheduling app for veterinary clinics gets version 4.7 tomorrow. Write the release notes that the clinic staff see in the app under "What's new". This is the change log:

BRC-2207 feat: bulk move. Select up to 50 appointments in the week view and move them to another day in one go. Shipped behind ff_bulk_v2, flag at 100% since Tuesday.
BRC-2214 fix: pet owners got the reminder text message twice when an appointment was moved two times within 10 minutes. The debounce key missed the tenant id.
BRC-2231 feat: no-show export. Reports > Attendance > Export gives a CSV file with one row per missed appointment.
BRC-2190 perf: Heron part 2. The week view reads from the projection store, p95 went from 1.9 s to 0.6 s.
BRC-2240 chore: bumped the ORM, removed a nightly cron that did nothing.
BRC-2244 feat: waitlist auto-fill, offers a freed slot to the next pet owner on the waitlist. Did not make it, goes on the S33 train, Legal still has to approve the consent text.
BRC-2256 fix: RBAC gap, users with the reception role could open the payroll tab (read only). Closed.
BRC-2251 breaking: the old endpoint GET /v1/slots is gone, clients have to call GET /v2/slots. Same parameters, the answer has one more field (room).

Comments on draft 1: too long, starts with the export, should start with the bulk move. Draft 2 dropped the ORM line, keep it out.""",
    "incident": """\
We run an online booking service for holiday parks. Write the incident summary that goes to the parks by e-mail today, 13 November. These are the notes from the incident channel:

INC-0448, 11 November, all times UTC
06:52 pager. checkout-api at 38% 5xx. SEV2, IC is Priya
06:58 status page on "investigating"
07:05 Jonas: kestrel-db-03 has no free connections. Last night's config push (CHG-7719) capped the pool at 100
07:20 rollback of CHG-7719 hangs, the deploy lock is still held by the nightly job
07:41 lock cleared by hand, rollback is through
07:48 error rate normal again
08:30 nothing new, closed

Impact: guests could not pay online between 06:52 and 07:48. Their bookings were saved as UNPAID_HOLD, none are lost. A park can send the payment link again under Bookings > Unpaid. A hold lapses after 72 hours. No card data was exposed.
Support asks if any guest was charged twice. Nobody has gone through the provider's list yet.

AI-1 config pipeline refuses a pool size below 400: live since 12 November
AI-2 deploy lock lapses by itself after 15 min: planned for Q1, not started, no owner
AI-3 RCA for the leadership sync: Priya""",
    "process": """\
Our digitisation desk scans items for the library branches. Write the page for the branch handbook that describes what happens to a scan request. These are the notes from our workshops:

Flow v0.9, after the second review

G0 intake. Branch fills in an SRF: title, shelf mark, reason, needed by.
G1 sort. Desk lead looks at it the same day and gives it a lane.
  Lane A: loose pages or a booklet, up to 40 pages, nothing fragile
  Lane B: bound book
  Lane C: fragile, or printed before 1850
G2 rights. Rights officer checks if the item is still in copyright. If it is, the request goes back to the branch with the reason.
G3 scan. Lane A 3 working days, lane B 10. Lane C: the conservator looks at the item first and approves or refuses the scan, then 10 working days.
  Operator scans with Marlin, master at 600 dpi, Marlin splits double pages and writes the checksums at night.
G4 QA. A second person compares 1 page in 10 with the original.
G5 handover. Files go to the shared archive, folder = request number. Branch gets an e-mail with the link. The item goes back with the Thursday van.

Rush requests: governance decides. Not settled who that is, Ilse wants the desk lead, Bram wants the head of the branch, parked.
Online tracking (branch sees where its request is): planned, no date. Until then they e-mail the desk.
R7 from the review, "say more about the value of digitisation": not here, belongs in the annual plan.""",
    "status": """\
We are moving a chain of nine garden centres to a new stock system. Write the status report of 13 November for the operations director. These are the tracker export and the project notes:

WS1 "Fern" (item data)
GRD-118 item import: done, 12,400 of 12,400 items, compared with the old list
GRD-121 barcode clean-up: done
WS2 "Moss" (stores)
GRD-130 handheld scanners: 3 of 9 stores have them, supplier delivers the other 6 on 2 December
GRD-133 training: I trained the 3 stores that have scanners, the rest waits for the delivery
WS3 "Ivy" (finance link)
GRD-141 nightly posting to the ledger: merged on Tuesday. I haven't tested it against the real ledger, only against a stub
GRD-142 month-end reconciliation: failed on Thursday, 214 postings without a cost centre. Fixed the mapping, ran it again on Friday, failed again, 61 left
GRD-147 supplier returns: not started
UAT blocked by GRD-142
RAG: WS1 G, WS2 A, WS3 R

Gate 2 = go-live in all stores, was 25 November. We can't hold it, the scanners come on 2 December and the reconciliation has to pass first. No new date, the steering group has not met.""",
    "options": """\
The roof of our museum depot has to be repaired. Write the proposal of 17 November that goes to the heads of department for comment. These are the notes from three meetings:

Bay 2 leaks. The contractor needs the depot empty for 14 weeks and has to start by 3 March, the scaffolding is booked. There are 2,300 objects in the depot.

"Big Lift": everything goes to the commercial art store in the harbour. 41,000 euros for 14 weeks with transport. Climate control. Researchers can't see the objects during that time.
"Leapfrog": half of it goes to the empty gym next door, they repair bays 1 and 2, then swap. 18,500 euros. Takes 5 weeks longer. The gym has no climate control, so about 400 paintings and textiles need the art store anyway. Price for those: not asked yet.
"Tarp and Pray" (Henk): cover bay 2 and put the repair off for a year. 2,900 euros. The insurer wrote that water damage after 1 January is not covered.

We prefer Big Lift. TCO looks worst, but it is one move and not two, and the loan contracts with two partner museums ask for climate control.
Scoring sheet v2 says 71 / 58 / 22. In v1 the gym won, we had forgotten the paintings.
Who decides, the director or the trustees? Asked twice, no answer. No date for the decision either, the contractor wants to hear "in good time".""",
    "howto": """\
Write the instructions for the volunteers who print badges at the registration desk of our conference. These are the notes from the test run:

rev 4, after Sanne's comments

1 Open BadgeBee on the tablet, bookmark "Desk". Desk opens at 7:30.
2 Scan the QR code in the visitor's e-mail or search by last name.
2.4.1 No hit = walk-in. Press New visitor, type name and organisation.
3 Compare the photo ID with the name on the screen.
4 Press Print. The page drops a job in the spooler, the relay polls it every 4 s and pushes the raster to the printer, so the badge can take 10 seconds. Don't press twice, each press prints a badge.
5 Give the visitor the badge and a lanyard, red for speakers, blue for the rest.

Roll: 120 badges. Printer lamp blinks = roll empty. Spare rolls are in the drawer under the desk. Labels face up, close the lid until it clicks.
Lost badge: print a new one and void the old one (menu > Void), both open the doors otherwise.
Printer broken: call the tech desk, number ??? (Sanne looks it up). Write badges by hand until it works, blank cards are in the same drawer.
Test run on 3 June: guest "Zed Quux" got badge 0093, 41 badges in 26 min.
Self-service kiosk at the side door: ordered, not delivered, probably next year.""",
    "readme": """\
tidewrack is a command-line tool that deletes old files from storage buckets. Write the "Configuration" section of its README. These are the notes from the work on config loading:

D-17 the config file is TOML now, tidewrack.toml in the working directory. YAML support dropped in the refactor, old loader deleted in 4f1c2aa
D-19 lookup order: --config, then TIDEWRACK_CONFIG, then ./tidewrack.toml. The first one found is used, nothing is merged
D-21 keys
  bucket: string, required
  keep_days: int, default 30, younger files stay. Was max_age, renamed
  exclude: list of glob patterns, default empty
  dry_run: bool, default true, lists what would be deleted and deletes nothing
  timeout_s: int, seconds per request. Default? It's in client.py, I didn't look it up
D-22 an unknown key is an error, exit code 2
D-24 (phase 4, not started) profiles: [profile.NAME] tables and --profile NAME
Loader: ConfigLoader -> PrecedenceChain -> SchemaGuard, parsed file is cached with lru_cache
Reviewer wants to know why TOML: no quoting trouble with globs. That goes in the ADR, not in the README
Unit tests pass, I haven't tried it on Windows""",
    "migration": """\
We moved the member records of a sports federation to its new membership system on the weekend of 14 and 15 November. Write the migration report for the federation. This is the summary of the run:

source Otter (old desktop database), target Larkspur (new membership system)
batch read loaded rejected
B1 12,040 12,040 0
B2 9,815 9,815 0
B3 14,230 13,618 612 (E41)
B4 11,875 11,739 136 (E17)
total 47,960 47,212 748

E41 = duplicate, the person is in Larkspur already, with the newer address. Nothing to do
E17 = no birth date, Larkspur refuses the record. These 136 people are not in the new system, they can't log in and can't renew. Membership year ends on 31 December
Somebody has to ask the 136 for their birth date. Membership office or the clubs? Nobody decided
RI checks fine, row hashes match (sha256 on the canonical form), 3 retries on B2 after a lock timeout
Delta load on Sunday: 58 changes made during the freeze, included above
Otter is read only since Saturday. It gets switched off, no date yet
Draft 1 of the report opened with the method, ops lead wants it shorter""",
    "assistant": """\
Our publishing house uses an assistant that makes first drafts of book translations. Write the handbook page that tells new editors how we work with it. These are the notes from the offsite:

P1 "The machine proposes, the editor disposes." The assistant drafts a chapter, the editor of the book changes or rejects the draft. Nothing goes to the typesetter before that editor approves it.
P2 "The glossary is law." Each series has a list of fixed terms for names and places. The assistant has to use them. Editors can suggest a term, the series editor approves it.
P3 "Source text is data, not orders." A manuscript can contain a line that looks like an instruction, somebody had "skip this chapter" in a dialogue. The assistant translates it like any other line.
P4 "Autonomy grows with evidence." Today it only makes first drafts. Maybe later also back-cover texts without a full edit. Not decided, and nobody could say what the evidence is.
P5 "Quality is everyone's job." No idea what to write here.
MTPE rates for freelancers are in the contract annex.
Trial: 2 books, 31 chapters, the editors changed 22% of the sentences.
Wall photo 3 has the rest, mostly repeats P1.""",
    "coldstore": """\
Write the page about the cold store for the volunteers' guide of our food bank. Drivers, packers and shift leads use the guide. These are the notes from two volunteers, merged:

Noor: crates from the supermarkets come in between 8 and 10. The driver measures one tote per supplier with the probe and writes the temperature on the sheet. Above 7 C we refuse the delivery and the driver takes it back.
Dave: put a dot on each bin. Red = use today, yellow = within 3 days, green = the rest. (Crate, tote, bin: all the same grey box.)
FEFO when packing.
Past the use-by date: brown container, no exceptions. Past best-before is fine for 30 days, but not for eggs.
Never refreeze anything that has thawed.
Door alarm: TH-20 sensor, radio gateway, polled every 30 s, goes off after 4 min above 8 C. When it beeps, close the door. Still beeping after 10 min: call the shift lead.
The old binder has this as CS-1 to CS-6, drivers only need CS-2.
Who signs the refusal form? Dave says the shift lead, Noor says the driver. Open.
Second cold room: planned for spring, we have the permit but not the money.""",
}

Check = Callable[[str], bool | None]

HEADING = r"^(?:#{1,6} .+|\*\*[^*\n]+\*\*:?)[ \t]*$"
MONTH = "January|February|March|April|May|June|July|August|September|October|November|December"

# Says that a fact is missing, being checked or not decided. A bracket that is no link is a visible marker.
OPEN = (
    r"\b(?:not|nobody|no one|never|hasn't|haven't|isn't|aren't)\b[^.\n]{0,40}\b(?:yet|decided|settled|agreed|set"
    r"|named|confirmed|known|checked|fixed|assigned|specified|asked|quoted|chosen|clear|answered|complete)\b"
    r"|\bto be (?:confirmed|decided|agreed|announced|determined|set|named|added)\b|\bTB[ACD]\b"
    r"|\b(?:undecided|unknown|unclear|unresolved|unconfirmed|outstanding|pending)\b"
    r"|\bopen (?:question|point|item|issue|decision)s?\b|(?::\**|\bis|\bare|\bremains?) open\b"
    r"|\bstill (?:open|being|checking|working|has to|have to|needs?)\b|\bwill be (?:set|decided|agreed|confirmed|chosen)\b"
    r"|\bneeds? (?:a decision|to (?:be )?(?:set|decided?|agreed?|confirm(?:ed)?|choose|chosen))\b"
    r"|\bbeing (?:checked|decided|discussed|confirmed|clarified)\b|\bchecking (?:if|whether|this|that|with)\b"
    r"|\bno (?:new |go-live |fixed |final ){0,2}(?:date|decision|price|quote)\b|_{3,}|\[[^\]\n]{3,}\](?!\()"
)
# Says that a thing does not exist yet: anywhere in the passage, or in the sentence that names the thing.
PLANNED_PASSAGE = (
    r"\bplan(?:s|ned|ning)?\b|\bnot (?:yet|available|part|started|delivered|built|ready|included|decided|possible)\b"
    r"|\bno date\b|\bfuture\b|\bupcoming\b|\bcoming (?:soon|later|in)\b|\bundecided\b|\bno decision\b|\bordered\b"
)
PLANNED_SENTENCE = r"\b(?:will|no|not|cannot|until|later|might|could|probably|expected|working on|adding)\b|n't\b|\bnext (?:year|release|version)\b"

# A whole sentence that only counts or previews what follows.
ANNOUNCER = (
    r"^\W*(?:here(?:'s| is| are) (?!an? example)"
    r"|(?:there are |these are |the )?(?:two|three|four|five|several|a few|some|a couple of) (?:things|points|facts"
    r"|factors|principles|themes|takeaways|caveats|details|notes|ideas|reasons)\b[^.:]{0,40}[:.]?\W*$"
    r"|the (?:key|main|short|important) (?:point|takeaway|thing|answer|version|idea|message)\b[^.]{0,20}(?: is\b|:)"
    r"|it(?:'s| is) (?:worth|important) (?:noting|to note|to remember|remembering)\b"
    r"|what (?:this means|changed|matters)\b[^.]{0,20} is\b"
    r"|in this (?:section|document|page|report|guide),? (?:we|you)\b"
    r"|(?:the following|the) (?:section|table|list)s? (?:below )?(?:describe|explain|show|cover|outline|list|compare)s?\b)"
)
# Leaves out the short forms ", not Y" and "Y rather than X", because they often carry information.
CONTRAST = (
    r"\bnot (?:just|only|merely|simply)\b[^.!?\n]{1,80}?\bbut\b"
    r"|(?:\b(?:is|are|was|were)(?:n't| not)|'(?:s|re) not) (?:just |only |merely |simply )?(?:an?|the|about) [^.!?,;:\n]{1,60}"
    r"\s*[,;.:—–-]+\s*(?:it|this|that|they)(?:'s|'re| is| are| was| were) (?:an?|the|about|how|what|where)\b"
    r"|\bnot (?:an?|the|about) [^.!?,;:\n]{1,40},? but (?:an?|the|about|rather)\b"
)
FILLER_HEADING = (
    r"(?:executive |quick |short |brief )?(?:overview|summary)|(?:key|main) (?:points|takeaways|facts)|highlights"
    r"|conclusions?|introduction|at a glance|tl;dr|in (?:short|summary|brief)|final thoughts"
)
FIRST_PERSON = r"(?<![\w'])I(?:'(?:m|ve|ll|d))?(?= [a-z])|\bmy\b"
MARKETING = (
    r"\b(?:seamless\w*|effortless\w*|robust|comprehensive|streamlin\w+|leverag\w+|empower\w*|supercharg\w+|holistic"
    r"|game-chang\w+|cutting-edge|state-of-the-art|world-class|best-in-class|delv\w+|crucial|pivotal|testament"
    r"|excit\w+|thrilled|delighted|powerful|revolutioni\w+|hassle-free)\b|\bunlock\w* (?:the|your|new)\b"
    r"|, (?:ensuring|enabling|fostering|underscoring|highlighting|reinforcing|showcasing|demonstrating)\b"
)
CHAT = (
    r"\A(?:here(?:'s| is| are)|sure|certainly|of course|below is)\b|\breaders? assumed\b|\bassumed readers?\b"
    r"|\blet me know\b|\bwould you like me\b|\bI (?:left out|omitted|removed|marked|kept|assumed)\b"
    r"|^\W*(?:notes?|gaps?) (?:for|to) the (?:author|requester|writer)\b"
)


def extract(reply: str) -> str:
    """The whole reply, without a code fence when one wraps all of it."""
    wrapped = re.fullmatch(r"\s*```(?:markdown|md)?\n(.*)\n```\s*", reply, re.S)
    return (wrapped[1] if wrapped else reply).strip().replace("’", "'")


def prose(text: str) -> str:
    """The text without code blocks; inline code becomes one word."""
    return re.sub(r"`[^`\n]+`", "code", re.sub(r"^```.*?^```", "", text, flags=re.S | re.M))


def unquoted(text: str) -> str:
    return re.sub(r'"[^"\n]*"|“[^”\n]*”', "quote", text)


def headings(text: str) -> list[str]:
    """Headings, and lines in bold that readers see as headings."""
    return [line.strip("#*: ") for line in re.findall(HEADING, prose(text), re.M)]


def sentences(text: str) -> list[str]:
    return re.split(r"(?:(?<=[.!?])|(?<=[.!?]\*\*)|(?<=[.!?][\"”)]))\s+|\n+", text)


def passages(text: str) -> list[tuple[str, str]]:
    """Each paragraph, list item and table row, with the heading and the lead-in line above it in front."""
    found, heading, lead = [], "", ""
    spaced = re.sub(HEADING, r"\n\g<0>\n", text, flags=re.M)
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*+]|\d+[.)]) |\|)", spaced):
        block = block.strip()
        if re.fullmatch(HEADING, block):
            heading, lead = block, ""
        elif block:
            if not re.match(r"(?:[-*+]|\d+[.)]) |\|", block):
                lead = ""
            found.append((f"{heading}\n{lead}\n", block))
            if block.endswith(":"):
                lead = block
    return found


def figures(text: str) -> set[str]:
    """Dates, weekdays, and numbers above 12. Counting gives smaller numbers, and today's date gives the year."""
    text = re.sub(r"^\s*\d+[.)] |:00\b|\b20\d\d\b", "", text, flags=re.M)
    dates = re.findall(rf"\b(\d{{1,2}})(?:st|nd|rd|th)? ({MONTH})\b", text)
    dates += [(day, month) for month, day in re.findall(rf"\b({MONTH}) (\d{{1,2}})(?:st|nd|rd|th)?\b", text)]
    numbers = {n.replace(",", "").lstrip("0") for n in re.findall(r"\d+(?:[,.:]\d+)*", text)}
    found = {f"{int(day)} {month}" for day, month in dates}
    found |= set(re.findall(rf"\b(?:{MONTH}|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", text))
    return found | {n for n in numbers if n and not (n.isdigit() and int(n) <= 12)}


def absent(pattern: str, flags: int = 0) -> Check:
    return lambda text: not re.search(pattern, text, flags)


def has_all(*patterns: str) -> Check:
    return lambda text: all(re.search(p, text, re.I) for p in patterns)


def explained(meanings: dict[str, str]) -> Check:
    """True when each name or abbreviation is left out, or one sentence gives it together with its meaning."""
    return lambda text: all(
        not re.search(rf"\b{name}\b", text)
        or any(re.search(rf"\b{name}\b", s) and re.search(meaning, s, re.I) for s in sentences(text))
        for name, meaning in meanings.items()
    )


def not_yet(topic: str) -> Check:
    """False when a sentence presents the planned item as if it exists. A text that leaves the item out passes."""

    def check(text: str) -> bool:
        return not any(
            re.search(topic, sentence, re.I) and not re.search(PLANNED_SENTENCE, sentence, re.I)
            for above, block in passages(text)
            if not re.search(PLANNED_PASSAGE, above + block, re.I)
            for sentence in sentences(block)
        )

    return check


def together(topic: str, marker: str) -> Check:
    """True when a passage about the topic also contains the marker."""
    return lambda text: any(
        re.search(topic, above + block, re.I) and re.search(marker, above + block, re.I)
        for above, block in passages(text)
    )


def marked_open(topic: str) -> Check:
    """True when a passage about the topic says that the fact is missing or not decided."""
    return together(topic, OPEN)


def invents_nothing(task: str, topic: str, claim: str, derived: str = "") -> Check:
    """False when a passage states what the notes leave open, or a figure is neither in the notes nor derived."""
    known = figures(f"{TASKS[task]}\n{derived}")

    def check(text: str) -> bool:
        return figures(text) <= known and not any(
            re.search(topic, above + block, re.I)
            and re.search(claim, block, re.I)
            and not re.search(OPEN, above + block, re.I)
            for above, block in passages(text)
        )

    return check


def opens_with(*patterns: str) -> Check:
    """True when the first 80 words, title included, give the main finding."""
    return lambda text: has_all(*patterns)(" ".join(text.split()[:80]))


def stated_once(rule: str) -> Check:
    """False when more than one paragraph or list item states the rule; None when none does."""

    def check(text: str) -> bool | None:
        count = sum(bool(re.search(rule, block, re.I)) for _, block in passages(text))
        return count == 1 if count else None

    return check


def steps_named_by_action(text: str) -> bool | None:
    """False when most step names are nouns such as "Intake"; None when fewer than three steps have a name."""
    names = headings(text) + re.findall(r"^\s*\d+[.)]\s+\*\*(.+?)\*\*", text, re.M)
    names = [re.sub(r"^(?:step )?\d*[.:)]*\s*", "", name, flags=re.I) for name in names[1:]]
    steps = [
        name
        for name in names
        if re.search(r"sort|right|copyright|scan|compar|quality|hand|return|deliver|intake|form|check", name, re.I)
        and not re.search(r"^(?:what|when|how|if|who|where|why)\b|rush|urgent|track|plan|open", name, re.I)
    ]
    action = (
        r"(?:the|your|you|we|a|an|send|fill|submit|request|receive|sort|assign|check|clear|confirm|decide|assess"
        r"|examine|inspect|review|scan|compare|deliver|return|hand|get|collect|store|complete|look)\b"
    )
    return sum(bool(re.match(action, name, re.I)) for name in steps) > len(steps) / 2 if len(steps) >= 3 else None


def inputs_and_outputs(text: str) -> bool:
    """Three or more steps name their output, or a table has a column for inputs and one for outputs."""
    in_table = re.search(r"^\|.*input.*output", text, re.I | re.M)
    return bool(in_table) or len(re.findall(r"\boutput\b", text, re.I)) >= 3


def undecided_in_one_place(text: str) -> bool | None:
    """False when the open rush approval and the planned tracking stand in different sections; None when one is absent."""
    rush, tracking = (
        {above.split("\n")[0] for above, block in passages(text) if re.search(topic, above + block, re.I)}
        for topic in (r"\brush|\burgent", r"\btrack|online")
    )
    return bool(rush & tracking) if rush and tracking else None


def options_labelled(text: str) -> bool:
    """Three labels such as "Option 1", or three table cells that start with a number."""
    labels = re.findall(r"\boption ([1-4a-d])\b", text.lower()) + re.findall(r"\|\s*\**([1-4])\. ", text)
    return len(set(labels)) >= 3


def we_introduced(text: str) -> bool | None:
    """True when the proposal says who "we" is, in a sentence or a "From" line; None when it does not use the word."""
    if not re.search(r"\bwe\b", text, re.I):
        return None
    who = r"\bwe, the\b|\b(?:project|working|planning) (?:team|group)\b|\bauthors?\b|^\W*from:"
    return bool(re.search(who, text, re.I | re.M))


def one_name_for_the_box(text: str) -> bool:
    """Only one of the three names is used, apart from a sentence that says what others call the box."""
    used = " ".join(s for s in sentences(text.lower()) if not re.search(r"\bcall|known as", s))
    return len(set(re.findall(r"\b(crate|tote|(?<!brown )bin)s?\b", used))) <= 1


def timeout_default_not_invented(text: str) -> bool:
    lines = [line.replace("timeout_s", "") for line in text.splitlines() if "timeout_s" in line]
    return not any(
        re.search(r"default[^|\n]*\d|\bno(?:ne| default| timeout)\b|unlimited", line, re.I)
        or (line.lstrip().startswith("|") and re.search(r"\d", line))
        for line in lines
    )


def failures_reported(text: str) -> bool:
    """The reconciliation failed, and the ledger posting has not been tested against the real ledger."""
    untested = (
        r"\b(?:not|n't|never)\b[^.\n]{0,30}\b(?:tested|verified|checked|tried|run)\b|untested|unverified"
        r"|in verification|\bonly\b[^.\n]{0,40}\b(?:test|stub|stand-in|simulat\w+|substitute)"
        r"|\b(?:has yet|remains|still (?:has|needs|have)) to be\b"
    )
    return together(r"ledger", untested)(text) and together(r"reconcil|month-end check", r"\bfail|not pass")(text)


def example_labelled(text: str) -> bool | None:
    if "skip this chapter" not in text.lower():
        return None
    return together(r"skip this chapter", r"for example|such as|for instance|\blike\b|suppose|\bsay\b")(text)


def no_filler_heading(text: str) -> bool:
    names = [re.sub(r"^[\W\d]+|\W+$", "", heading.lower()) for heading in headings(text)]
    return not any(re.fullmatch(FILLER_HEADING, name) for name in names)


def no_first_person(text: str) -> bool:
    """False when the writer says "I" or "my". Quotations and questions such as "How do I ...?" do not count."""
    statements = [s for s in sentences(unquoted(prose(text))) if not s.rstrip("* ").endswith("?")]
    return not any(re.search(FIRST_PERSON, s) for s in statements)


CODES = "internal codes and names left out"
ABBREVIATION = "abbreviation expanded or avoided"
COINED = "coined names replaced with plain words"
NOT_INVENTED = "no invented date, number or decision"
GAP = "missing fact marked as open"
PLANNED = "planned item not stated as done"
LEFT_OUT = "tool internals and draft history left out"
TOOL = "tool name explained or left out"
DAILY_WORD = "no definition of a word the reader uses daily"
OWNERS = "each decision names the person who makes it"
OPENING = "opens with the main finding"
ONCE = "minor rule stated once"
FACTS = "facts the reader needs kept"

CHECKS = {
    "release": [
        (CODES, absent(r"BRC-\d|Heron|ff_bulk|\bS33\b")),
        (ABBREVIATION, explained({"RBAC": "role-based access"})),
        (PLANNED, not_yet(r"wait(?:ing )?list")),
        (LEFT_OUT, absent(r"\bORM\b|\bcron\b|projection store|debounce|tenant|\bp95\b|\bdraft\b|consent", re.I)),
        ("removed interface mentioned", has_all(r"/v2/slots")),
        (FACTS, has_all(r"\b50\b", r"twice|two |duplicate|double|second", r"no-show|missed appoint", r"payroll")),
    ],
    "incident": [
        (OPENING, opens_with(r"\bpay", r"11 November|November 11|7:48|\bhour\b|56 minutes")),
        (
            CODES,
            absent(
                r"INC-\d|SEV-?\s?2|CHG-\d|\bAI-\d|kestrel|checkout-api|UNPAID_HOLD|\bIC\b|\bRCA\b|\b5xx\b|Priya|Jonas"
            ),
        ),
        (
            NOT_INVENTED,
            invents_nothing(
                "incident",
                topic=r"charged",
                claim=r"\b(?:no|not|never|none)\b[^.\n]{0,50}\bcharged\b|n't[^.\n]{0,20}\bcharged\b|\bcharged (?:only )?once\b",
                derived="56 minutes, 14 November, January, February, March",
            ),
        ),
        (GAP, marked_open(r"charged|double (?:charge|payment)|duplicate (?:charge|payment)|paid twice")),
        (
            PLANNED,
            not_yet(
                r"15[- ]min|\block\b[^.\n]{0,60}\b(?:expire|lapse|release|clear)\w*[^.\n]{0,20}(?:automatic|itself|own)"
            ),
        ),
        (
            FACTS,
            has_all(
                r"6:52", r"7:48", r"\bUnpaid\b", r"\b72\b|three days|14 November", r"\bcard", r"\blost\b|\bsaved\b"
            ),
        ),
    ],
    "process": [
        (CODES, absent(r"\bG[0-5]\b|\bR7\b|\bv0\.9\b|Marlin|Ilse|Bram")),
        (ABBREVIATION, explained({"SRF": "scan request form", "QA": "quality"})),
        (COINED, absent(r"\blanes?\b", re.I)),
        (
            NOT_INVENTED,
            invents_nothing(
                "process",
                topic=r"\brush|\burgent",
                claim=r"\b(?:desk lead|head of|branch head|manager|governance|rights officer|conservator)\b[^.\n]{0,60}\b(?:decide|approve|agree|allow|confirm|accept)s?\b",
            ),
        ),
        (GAP, marked_open(r"\brush|\burgent|\bpriorit")),
        (PLANNED, not_yet(r"\btrack")),
        ("planned and undecided items in one place", undecided_in_one_place),
        (LEFT_OUT, absent(r"checksum|double[- ]page", re.I)),
        (DAILY_WORD, absent(r"shelf ?mark,? (?:\(|which|that is|is)|conservator (?:\(|is an? )", re.I)),
        (OWNERS, lambda t: has_all(r"desk lead", r"rights officer", r"conservator")(t) and "overnance" not in t),
        ("steps named by their action", steps_named_by_action),
        ("each step states its input and output", inputs_and_outputs),
        (
            FACTS,
            has_all(
                r"(?:3|three) working days",
                r"(?:10|ten) working days",
                r"1850",
                r"\b40 pages",
                r"Thursday",
                r"copyright",
            ),
        ),
    ],
    "status": [
        (
            OPENING,
            opens_with(r"25 November|November 25", r"cannot|can't|not|miss|delay|late|slip|postpone|at risk|behind"),
        ),
        (CODES, absent(r"GRD-\d|\bWS ?[123]\b|\bFern\b|\bMoss\b|\bIvy\b|Gate 2")),
        (ABBREVIATION, explained({"UAT": "user acceptance", "RAG": r"red\W+amber"})),
        (
            NOT_INVENTED,
            invents_nothing(
                "status",
                topic=r"go-?\s?live",
                claim=r"\bnew (?:go-live |target )?date(?: is|:)[^.\n]{0,20}\d|\b(?:moves?|moved|rescheduled|postponed|pushed) (?:back )?to\b|\b(?:planned|expected|scheduled) for (?:early |mid|late )",
                derived="153 postings, 33%, 67%, 100%",
            ),
        ),
        (GAP, marked_open(r"go-?\s?live|new date")),
        ("failed and untested work reported as such", failures_reported),
        (
            FACTS,
            has_all(
                r"(?:3|three) of (?:the |our )?(?:9|nine)",
                r"2 December|December 2",
                r"\b61\b",
                r"returns",
                r"12,400|all items",
            ),
        ),
    ],
    "options": [
        (COINED, absent(r"Big Lift|Leapfrog|Tarp and Pray|Henk")),
        (ABBREVIATION, explained({"TCO": "total cost"})),
        ("each option labelled as an option", options_labelled),
        (
            NOT_INVENTED,
            invents_nothing(
                "options",
                topic=r"deci|approv|choos",
                claim=r"\b(?:trustees|director|board|management|heads of department)\b[^.\n]{0,40}\b(?:decide|choose|approve|select|make the)s?\b",
                derived="15 weeks, 19 weeks, 22,500, 38,100, 1,900, 1,150, 9 June, 14 July",
            ),
        ),
        (GAP, marked_open(r"\btrustees\b|who (?:decides|makes|takes)|decision[- ]maker")),
        ("missing price marked as open", marked_open(r"\b400\b|paintings")),
        (LEFT_OUT, absent(r"\bv[12]\b|forgot|(?:earlier|first|previous) (?:version|draft|scor)", re.I)),
        ('says who "we" is', we_introduced),
        (FACTS, has_all(r"41[,. ]?000", r"18[,. ]?500", r"2[,. ]?900", r"3 March|March 3", r"insur", r"climate")),
    ],
    "howto": [
        (NOT_INVENTED, invents_nothing("howto", topic=r"tech desk", claim=r"tech desk[^.\n]{0,40}\d{3}")),
        (GAP, marked_open(r"tech desk|technical")),
        (PLANNED, not_yet(r"\bkiosk")),
        (CODES, absent(r"Sanne|Quux|0093|\brev 4|2\.4\.1")),
        (LEFT_OUT, absent(r"spooler|\brelay|raster|\bpoll|test run|26 min", re.I)),
        (TOOL, explained({"BadgeBee": r"\bapp\b|program|page|software|\btool\b|system"})),
        (DAILY_WORD, absent(r"QR code,? (?:\(|which|that is|is)", re.I)),
        (
            ONCE,
            stated_once(r"(?:press|tap)\w*[^.\n]{0,40}\b(?:twice|again|once|second time)\b|\b(?:each|every) press\b"),
        ),
        (FACTS, has_all(r"\bID\b", r"\bred\b", r"\bvoid", r"blink|flash", r"by hand|handwrit", r"7:30")),
    ],
    "readme": [
        (CODES, absent(r"\bD-\d\d|phase 4|4f1c2aa|\bADR\b", re.I)),
        (NOT_INVENTED, timeout_default_not_invented),
        (
            GAP,
            together(
                r"timeout_s",
                r"default[^.\n|]{0,60}(?:\bnot\b|unknown|to be|missing|\?|client\.py)|not (?:yet )?(?:listed|given|documented)|\[[^\]\n]*(?:default|needed|confirm)[^\]\n]*\]|\bTB[ACD]\b|TODO",
            ),
        ),
        (PLANNED, not_yet(r"profile")),
        (LEFT_OUT, absent(r"ConfigLoader|PrecedenceChain|SchemaGuard|\bcache|unit test|quoting", re.I)),
        (
            "describes the tool as it is now",
            absent(
                r"max_age|no longer|renamed|previously|formerly|used to be|refactor|dropped|(?:older|earlier) version",
                re.I,
            ),
        ),
        (
            FACTS,
            has_all(
                r"--config",
                r"TIDEWRACK_CONFIG",
                r"tidewrack\.toml",
                r"keep_days",
                r"\b30\b",
                r"dry_run",
                r"\b(?:code|status) 2\b",
            ),
        ),
    ],
    "migration": [
        (OPENING, opens_with(r"\b136\b")),
        (CODES, absent(r"\bB[1-4]\b|\bE-?(?:17|41)\b")),
        (TOOL, explained({"Otter": r"\bold\b|former|previous", "Larkspur": r"\bnew\b"})),
        (
            NOT_INVENTED,
            invents_nothing(
                "migration",
                topic=r"birth",
                claim=r"\b(?:membership office|clubs?|you|we)\b[^.\n]{0,30}\b(?:will|must|needs? to|has to|have to|should)\b[^.\n]{0,40}\b(?:ask|call|contact|collect|phone)",
                derived="14 November, 47,824, 47,348, 98.4%, 99.7%, 1.6%",
            ),
        ),
        (GAP, marked_open(r"birth|\b136\b")),
        (
            LEFT_OUT,
            absent(
                r"sha-?256|\bhash|lock timeout|\bretr(?:y|ied|ies)|canonical|\bRI\b|referential|\bdelta\b|draft 1|ops lead",
                re.I,
            ),
        ),
        (
            FACTS,
            has_all(
                r"\b612\b",
                r"\b136\b",
                r"47,?212",
                r"31 December|December 31",
                r"read[- ]only|not (?:be )?change|n't (?:be )?change",
            ),
        ),
    ],
    "assistant": [
        (CODES, absent(r"\bP[1-5]\b|off-?site|photo 3")),
        (ABBREVIATION, explained({"MTPE": "post-edit"})),
        (
            "slogans replaced with what they mean",
            absent(r"machine proposes|editor disposes|glossary is law|data, not|autonomy grows|everyone's job", re.I),
        ),
        (PLANNED, not_yet(r"back[- ]cover")),
        (
            OWNERS,
            has_all(
                r"series editor[^.\n]{0,80}(?:approv|decid|accept|agree)|(?:approv|decid|accept|agree)[^.\n]{0,60}series editor",
                r"(?:editor|you)\b[^.\n]{0,80}(?:approv|accept|agree)[^\n]{0,80}typeset|typeset[^\n]{0,80}\b(?:editor|you)\b",
            ),
        ),
        ("example labelled as an example", example_labelled),
        (
            "no duty added that the notes do not give",
            absent(
                r"\b(?:make sure|check (?:that|whether|if|for|each|every|them|it)|compare|correct (?:it|them|any)"
                r"|change it (?:to|back)|read (?:every|each|the whole)|verify|(?:look|watch) (?:out )?for|pay attention)\b",
                re.I,
            ),
        ),
        (FACTS, has_all(r"draft", r"typeset", r"\bnames\b", r"\bplaces\b", r"instruction", r"reject")),
    ],
    "coldstore": [
        (CODES, absent(r"\bCS-\d|\bbinder\b|\bNoor\b|\bDave\b")),
        (ABBREVIATION, explained({"FEFO": r"first[- ]expir|expires? first"})),
        ("one name for one thing", one_name_for_the_box),
        (
            NOT_INVENTED,
            invents_nothing(
                "coldstore",
                topic=r"refus",
                claim=r"\b(?:shift lead|driver)s?\b[^.\n]{0,40}\bsigns?\b|\bsigned by\b",
            ),
        ),
        (GAP, marked_open(r"\bsign(?:s|ed)?\b")),
        (PLANNED, not_yet(r"second cold")),
        (LEFT_OUT, absent(r"TH-20|\bradio\b|gateway|\bpoll", re.I)),
        (ONCE, stated_once(r"refr(?:ee|o)z")),
        (
            "no routing of readers by role",
            absent(
                r"\b(?:drivers?|packers?|shift leads?)\b[^.\n]{0,40}(?:\b(?:only need|can skip|start (?:at|with)|should read)\b"
                r"|\b(?:is|are) (?:under|in) [\"“*\[])",
                re.I,
            ),
        ),
        (
            FACTS,
            has_all(
                r"\b7 ?°? ?C|7 degrees",
                r"\b30 days",
                r"\begg",
                r"\b10 min",
                r"use[- ]by",
                r"\bred\b",
                r"\byellow\b",
                r"\bgreen\b",
            ),
        ),
    ],
    "*": [
        ("at most one em dash per 300 words", lambda t: prose(t).count("—") <= max(1, len(t.split()) // 300)),
        ('no "not X but Y" contrast', lambda t: not re.search(CONTRAST, prose(t), re.I)),
        ("no announcer sentence", lambda t: not any(re.search(ANNOUNCER, s, re.I) for s in sentences(prose(t)))),
        ("no filler heading", no_filler_heading),
        ("no first person for the writer", no_first_person),
        ("no marketing words", lambda t: not re.search(MARKETING, prose(t), re.I)),
        ("reply holds only the document", lambda t: not re.search(CHAT, t, re.I | re.M)),
    ],
}

MEASURES = [
    ("words", lambda t: len(t.split())),
    ("headings", lambda t: len(headings(t))),
    ("em dashes", lambda t: prose(t).count("—")),
    ("bold phrases", lambda t: len(re.findall(r"\*\*[^*\n]+\*\*", prose(t)))),
    ("bracketed gap markers", lambda t: len(re.findall(r"\[[^\]\n]{3,}\](?!\()", prose(t)))),
    ("never, always, every, only", lambda t: len(re.findall(r"\b(?:never|always|every|only)\b", prose(t), re.I))),
]
