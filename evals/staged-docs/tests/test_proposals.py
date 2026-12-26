"""Tests for scripts/proposals.py of the staged-docs skill (stdlib unittest).

Set PROPOSALS_PY to test a copy of the script in another place.
"""

import contextlib
import importlib.util
import io
import json
import os
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
SCRIPT = Path(
    os.environ.get(
        "PROPOSALS_PY",
        str(REPO / ".claude" / "skills" / "staged-docs" / "scripts" / "proposals.py"),
    )
)
_spec = importlib.util.spec_from_file_location("proposals", SCRIPT)
assert _spec and _spec.loader
proposals = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(proposals)

DOC = """# Title

See [the guide](guide.md) and run `make test` before you start.

- First item
- Second item

```mermaid
flowchart LR
  A --> B
```

Last paragraph here. Press <kbd>Ctrl</kbd> to stop.
"""

APPLIED = """See [the manual](manual.md) and run `make check` before you start.

- First item
- Second item

Added paragraph.

```mermaid
flowchart LR
  A --> C
```

Final paragraph here. Press <kbd>Ctrl</kbd> to stop.
"""

NOTES = """---
skill: staged-docs
topic: "How a change ships"
---

# Working notes: How a change ships

## Checks

- `\\[ASSUMPTION` an assumption mark is still in the text
- `(?i)\\bacme\\b` no company names

## Decisions
"""

TEMPLATE = (
    '<html><body><script id="sd-data" type="application/json">/*SD-DATA*/null'
    "</script></body></html>"
)


def fix(pid, action, **fields):
    return {
        "id": pid,
        "type": "fix",
        "action": action,
        "file": "docs/a.md",
        "why": "The reader gets lost.",
        "sources": ["docs/a.md:1"],
        "priority": "high",
        "lens": "reader",
        **fields,
    }


def base_proposals():
    return [
        fix(
            "P-001",
            "change",
            old="guide](guide.md) and run `make test`",
            new="manual](manual.md) and run `make check`",
        ),
        fix("P-002", "change", old="A --> B", new="A --> C"),
        fix(
            "P-003",
            "add",
            anchor="- Second item",
            new="\n\nAdded paragraph.",
            reader_question="What comes next?",
        ),
        {
            **fix("P-004", "change"),
            "type": "decision",
            "old": "Last paragraph here.",
            "options": [
                {"id": "a", "label": "Keep it", "new": None},
                {"id": "b", "label": "Say final", "new": "Final paragraph here."},
            ],
            "recommended": "a",
        },
        fix("P-005", "remove", old="# Title\n\n"),
    ]


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = proposals.main([str(a) for a in argv])
    return code, out.getvalue()


class Round(unittest.TestCase):
    """A working folder with NOTES.md, docs/a.md and reviews/r1-review/."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        (self.work / "docs").mkdir()
        self.doc = self.work / "docs" / "a.md"
        self.doc.write_text(DOC)
        (self.work / "NOTES.md").write_text(NOTES)
        self.round = self.work / "reviews" / "r1-review"
        self.round.mkdir(parents=True)
        template = self.work / "template.html"
        template.write_text(TEMPLATE)
        env = mock.patch.dict(os.environ, {"STAGED_DOCS_TEMPLATE": str(template)})
        env.start()
        self.addCleanup(env.stop)
        self.write(base_proposals())

    def write(self, items):
        data = {
            "round": "r1-review",
            "kind": "review",
            "root": "../..",
            "proposals": items,
        }
        (self.round / "proposals.json").write_text(json.dumps(data))

    def decide(self, **records):
        decisions = {
            pid.replace("_", "-"): {"status": "accepted", "option": None, **rec}
            for pid, rec in records.items()
        }
        (self.round / "decisions.json").write_text(json.dumps(decisions))

    def decisions(self):
        return json.loads((self.round / "decisions.json").read_text())


class CheckTest(Round):
    def check(self, items):
        self.write(items)
        return run("check", self.round)

    def test_valid_file_passes(self):
        code, out = run("check", self.round)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip().splitlines()[-1], "OK: 5 proposals")

    def test_duplicate_id(self):
        code, out = self.check(base_proposals() + [fix("P-001", "remove", old="Title")])
        self.assertEqual(code, 1)
        self.assertIn("P-001: duplicate id", out)

    def test_old_text_found_twice(self):
        code, out = self.check([fix("P-006", "change", old="item", new="entry")])
        self.assertEqual(code, 1)
        self.assertIn("P-006: old text found 2 times in docs/a.md", out)
        self.assertEqual(out.strip().splitlines()[-1], "1 problems")

    def test_old_text_missing(self):
        code, out = self.check([fix("P-006", "change", old="Nowhere", new="x")])
        self.assertEqual(code, 1)
        self.assertIn("P-006: old text found 0 times in docs/a.md", out)

    def test_overlapping_proposals(self):
        items = base_proposals() + [fix("P-006", "remove", old="the guide](guide")]
        code, out = self.check(items)
        self.assertEqual(code, 1)
        self.assertRegex(out, r"P-00[16]: overlaps P-00[16] in docs/a.md")

    def test_add_without_reader_question(self):
        items = base_proposals()
        del items[2]["reader_question"]
        code, out = self.check(items)
        self.assertEqual(code, 1)
        self.assertIn("P-003: reader_question is required for add", out)

    def test_recommended_option_missing(self):
        items = base_proposals()
        items[3]["recommended"] = "z"
        code, out = self.check(items)
        self.assertEqual(code, 1)
        self.assertIn("P-004: recommended option z does not exist", out)

    def test_notes_check_matches_new_text(self):
        items = base_proposals()
        items[1]["new"] = "A --> C [ASSUMPTION A-1]"
        items[3]["options"][1]["new"] = "Acme ships it."
        code, out = self.check(items)
        self.assertEqual(code, 1)
        self.assertIn(
            "P-002: new text: an assumption mark is still in the text: [ASSUMPTION", out
        )
        self.assertIn("P-004: option b: no company names: Acme", out)

    def test_check_blames_only_matches_the_replaced_text_lacks(self):
        marked = "Last paragraph [ASSUMPTION A-1] here."
        self.doc.write_text(DOC.replace("Last paragraph here.", marked))
        code, out = self.check(
            [
                fix("P-006", "change", old=marked, new="The end [ASSUMPTION A-1]."),
                fix(
                    "P-007", "change", old="- First item", new="- One [ASSUMPTION A-2]"
                ),
            ]
        )
        self.assertEqual(code, 1)
        self.assertNotIn("P-006", out)
        self.assertIn("P-007: new text: an assumption mark", out)
        # An addition replaces nothing, so a mark in its anchor does not count.
        addition = fix(
            "P-008",
            "add",
            anchor=marked,
            new=" More [ASSUMPTION A-1].",
            reader_question="?",
        )
        code, out = self.check([addition])
        self.assertEqual(code, 1)
        self.assertIn("P-008: new text: an assumption mark", out)

    def test_paragraph_addition_needs_an_anchor_that_ends_its_paragraph(self):
        def add(pid, anchor, new):
            return fix(pid, "add", anchor=anchor, new=new, reader_question="?")

        code, out = self.check(
            [
                add("P-006", "- First item", "\n\nNew paragraph."),
                add("P-007", "Last paragraph here.", " One more sentence."),
                add("P-008", "to stop.", "\n\nThe end."),
                add("P-009", "before you start.", "\n\nNext."),
            ]
        )
        self.assertEqual(code, 1)
        self.assertEqual(
            out.strip().splitlines(),
            ["P-006: anchor does not end its paragraph", "1 problems"],
        )

    def test_options_on_a_fix_are_a_problem_not_a_crash(self):
        items = base_proposals()
        items[0]["options"] = [{"bad": 1}]
        items[1]["options"] = "x"
        code, out = self.check(items)
        self.assertEqual(code, 1)
        self.assertIn("P-001: options are only for decisions", out)
        self.assertIn("P-002: options are only for decisions", out)
        self.assertEqual(out.strip().splitlines()[-1], "2 problems")


class ChecksHeadingTest(Round):
    def test_heading_that_starts_with_checks_loads_until_the_next_section(self):
        notes = NOTES.replace("## Checks", "## Checks (regex)")
        notes += "\n- `Title` a list item in another section, not a check\n"
        (self.work / "NOTES.md").write_text(notes)
        self.doc.write_text("# Title\n\nOne [ASSUMPTION A-1].\n")
        code, out = run("lint", "--notes", self.work / "NOTES.md", self.doc)
        self.assertEqual(code, 1)
        self.assertIn(":3: an assumption mark is still in the text", out)
        self.assertNotIn("not a check", out)

    def test_no_checks_prints_a_warning_and_goes_on(self):
        notes = self.work / "NOTES.md"
        notes.write_text(NOTES.replace("## Checks", "## Rules"))
        commands = (["lint", self.doc], ["check", self.round])
        for argv in ([*command, "--notes", notes] for command in commands):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = proposals.main([str(a) for a in argv])
            self.assertEqual(code, 0, out.getvalue())
            self.assertEqual(
                err.getvalue(),
                f"warning: no checks found under '## Checks' in {notes}\n",
            )
            self.assertTrue(out.getvalue().startswith("OK: "))


class LintTest(Round):
    def test_reports_file_and_line(self):
        self.doc.write_text("# Title\n\nOne.\nTwo [ASSUMPTION A-1] here.\n")
        code, out = run("lint", "--notes", self.work / "NOTES.md", self.work / "docs")
        self.assertEqual(code, 1)
        self.assertIn(
            f"{self.doc.as_posix()}:4: an assumption mark is still in the text: "
            "[ASSUMPTION",
            out,
        )

    def test_clean_files_pass(self):
        code, out = run("lint", "--notes", self.work / "NOTES.md", self.doc)
        self.assertEqual(code, 0, out)

    def test_skips_fenced_code_and_code_spans(self):
        self.doc.write_text(
            "# Title\n"
            "\n"
            "Prose [ASSUMPTION A-1] here.\n"
            "\n"
            "```text\n"
            "code [ASSUMPTION A-2]\n"
            "```\n"
            "\n"
            "~~~~\n"
            "~~~\n"
            "tilde [ASSUMPTION A-3]\n"
            "~~~~\n"
            "\n"
            "- item\n"
            "\n"
            "  ```\n"
            "  indented [ASSUMPTION A-4]\n"
            "  ```\n"
            "\n"
            "Inline `[ASSUMPTION A-5]` and ``x `[ASSUMPTION A-6]` y`` code.\n"
            "After [ASSUMPTION A-7] the code.\n"
        )
        code, out = run("lint", "--notes", self.work / "NOTES.md", self.doc)
        self.assertEqual(code, 1)
        lines = [line for line in out.splitlines() if "ASSUMPTION" in line]
        self.assertEqual(
            [line.split(": ")[0] for line in lines],
            [f"{self.doc.as_posix()}:3", f"{self.doc.as_posix()}:21"],
        )


class ApplyTest(Round):
    def test_applies_change_remove_add_and_decision(self):
        self.decide(P_001={}, P_002={}, P_003={}, P_004={"option": "b"}, P_005={})
        code, out = run("apply", self.round)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.doc.read_text(), APPLIED)
        self.assertTrue(all(r["applied"] for r in self.decisions().values()))

    def test_lists_what_is_left_for_the_agent(self):
        items = base_proposals()
        items[1]["manual"] = True
        self.write(items)
        self.decide(P_002={}, P_004={"option": "a"})
        code, out = run("apply", self.round)
        self.assertEqual(code, 0, out)
        left = out.split("Left for the agent:")[1]
        self.assertIn("P-002: manual", left)
        self.assertNotIn("P-004", left)  # a "keep" option is done, not left
        self.assertEqual(self.doc.read_text(), DOC)

    def test_second_run_changes_nothing(self):
        self.decide(P_001={}, P_003={}, P_005={})
        run("apply", self.round)
        text, decisions = (
            self.doc.read_text(),
            (self.round / "decisions.json").read_text(),
        )
        code, out = run("apply", self.round)
        self.assertEqual(code, 0, out)
        self.assertIn("Applied: 0. Already applied: 3.", out)
        self.assertEqual(self.doc.read_text(), text)
        self.assertEqual((self.round / "decisions.json").read_text(), decisions)

    def test_skips_text_that_no_longer_matches(self):
        self.decide(P_001={}, P_002={})
        self.doc.write_text(DOC.replace("`make test`", "`make all`"))
        code, out = run("apply", self.round)
        self.assertEqual(code, 1)
        self.assertIn("P-001: skipped, old text found 0 times in docs/a.md", out)
        self.assertFalse(self.decisions()["P-001"].get("applied"))
        self.assertTrue(self.decisions()["P-002"]["applied"])
        self.assertIn("A --> C", self.doc.read_text())

    def test_defaults_take_recommended_options_but_not_additions(self):
        code, out = run("apply", self.round, "--defaults")
        self.assertEqual(code, 0, out)
        decisions = self.decisions()
        self.assertNotIn("P-003", decisions)
        self.assertEqual(decisions["P-004"]["status"], "default")
        self.assertEqual(decisions["P-004"]["option"], "a")
        self.assertEqual(decisions["P-001"]["status"], "default")
        self.assertRegex(decisions["P-001"]["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")
        text = self.doc.read_text()
        self.assertIn("[the manual](manual.md)", text)
        self.assertNotIn("Added paragraph.", text)
        self.assertIn("Kept: 1.", out)
        self.assertTrue(decisions["P-004"]["applied"])

    def test_keep_option_is_done_without_an_edit(self):
        self.decide(P_004={"option": "a"})
        code, out = run("apply", self.round)
        self.assertEqual(code, 0, out)
        self.assertIn("Applied: 0. Kept: 1. Already applied: 0.", out)
        self.assertNotIn("Left for the agent", out)
        self.assertTrue(self.decisions()["P-004"]["applied"])
        self.assertEqual(self.doc.read_text(), DOC)
        code, out = run("apply", self.round)
        self.assertIn("Applied: 0. Already applied: 1.", out)

    def test_interrupted_run_never_repeats_an_addition(self):
        self.decide(P_001={}, P_003={})
        save, calls = proposals.save_json, []

        def save_once_then_stop(*args):
            calls.append(args)
            if len(calls) > 1:
                raise KeyboardInterrupt
            save(*args)

        with (
            mock.patch.object(proposals, "save_json", save_once_then_stop),
            self.assertRaises(KeyboardInterrupt),
        ):
            run("apply", self.round)
        # P-001 was saved with its edit; P-003 is in the file but not in decisions.
        self.assertTrue(self.decisions()["P-001"]["applied"])
        self.assertFalse(self.decisions()["P-003"].get("applied"))
        self.assertEqual(self.doc.read_text().count("Added paragraph."), 1)
        code, out = run("apply", self.round)
        self.assertEqual(code, 0, out)
        self.assertIn("Applied: 0. Already applied: 2.", out)
        self.assertEqual(self.doc.read_text().count("Added paragraph."), 1)
        self.assertTrue(self.decisions()["P-003"]["applied"])

    def test_dry_run_writes_nothing(self):
        self.decide(P_001={})
        before = (self.round / "decisions.json").read_text()
        code, out = run("apply", self.round, "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("-See [the guide](guide.md)", out)
        self.assertIn("+See [the manual](manual.md)", out)
        self.assertEqual(self.doc.read_text(), DOC)
        self.assertEqual((self.round / "decisions.json").read_text(), before)


def marks(md):
    return re.findall(r"<(del|ins|mark) [^>]*>(.*?)</\1>", md)


def strip(md, drop, keep):
    """The text with drop's marks removed with their content, and keep's unwrapped."""
    md = re.sub(rf"<{drop} [^>]*>.*?</{drop}>", "", md)
    return " ".join(re.sub(rf"</?{keep}[^>]*>", "", md).split())


class PageDataTest(Round):
    def blocks(self):
        return proposals.page_data(self.round, None)["files"][0]["blocks"]

    def block_of(self, pid):
        blocks = self.blocks()
        return next(b for b in blocks if b["ids"] == [pid])

    def test_paragraph_change_is_a_word_diff(self):
        block = self.block_of("P-001")
        self.assertEqual(block["kind"], "diff")
        md = block["md"]
        self.assertIn('<del class="sd-old" data-id="P-001">', md)
        self.assertIn('<ins class="sd-new" data-id="P-001">', md)
        for _, content in marks(md):
            self.assertEqual(content.count("`") % 2, 0, content)
            self.assertEqual(content.count("["), content.count("]"), content)
            self.assertEqual(content.count("("), content.count(")"), content)
        old = "See [the guide](guide.md) and run `make test` before you start."
        new = "See [the manual](manual.md) and run `make check` before you start."
        self.assertEqual(strip(md, "ins", "del"), old)
        self.assertEqual(strip(md, "del", "ins"), new)

    def test_change_in_mermaid_replaces_the_block(self):
        block = self.block_of("P-002")
        self.assertEqual(block["kind"], "replaced")
        self.assertIn("A --> C", block["md"])
        self.assertIn("A --> B", block["before"])
        self.assertTrue(block["md"].startswith("```mermaid"))

    def test_addition_follows_its_anchor_block(self):
        blocks = self.blocks()
        anchor = next(i for i, b in enumerate(blocks) if "- Second item" in b["md"])
        self.assertEqual(
            blocks[anchor + 1],
            {"md": "Added paragraph.", "ids": ["P-003"], "kind": "added"},
        )

    def test_decision_and_removal(self):
        decision = self.block_of("P-004")
        self.assertEqual(decision["kind"], "decision")
        self.assertIn(
            '<mark class="sd-target" data-id="P-004">Last paragraph here.</mark>',
            decision["md"],
        )
        removed = self.block_of("P-005")
        self.assertEqual(removed["kind"], "removed")
        self.assertEqual(
            removed["md"], '# <del class="sd-old" data-id="P-005">Title</del>'
        )

    def test_page_data_fields(self):
        data = proposals.page_data(self.round, None)
        self.assertEqual(data["title"], "r1-review: How a change ships")
        self.assertEqual(data["proposals"]["P-001"]["group"], "reader")
        self.assertEqual(data["proposals"]["P-003"]["words_delta"], 2)
        self.assertEqual(data["proposals"]["P-004"]["words_delta"], 0)
        self.assertEqual(data["decisions"]["P-001"], {"status": "open"})

    def test_written_page_escapes_the_json(self):
        code, out = run("page", self.round)
        self.assertEqual(code, 0, out)
        page = (self.round / "review.html").read_text()
        payload = re.search(
            r'<script id="sd-data" type="application/json">(.*?)</script>',
            page,
            re.DOTALL,
        )[1]
        self.assertNotIn("<", payload)
        self.assertIn("\\u003ckbd>Ctrl\\u003c/kbd>", payload)
        data = json.loads(payload)
        self.assertEqual(data["mode"], "review")
        self.assertIsNone(data["api"])
        self.assertIn("<kbd>Ctrl</kbd>", json.dumps(data))

    def test_real_template_takes_the_data(self):
        real = SCRIPT.parent.parent / "assets" / "review.html"
        if not real.is_file():
            self.skipTest("assets/review.html is not written yet")
        with mock.patch.dict(os.environ, {"STAGED_DOCS_TEMPLATE": ""}):
            page = proposals.render_page(proposals.page_data(self.round, None))
        self.assertNotIn(proposals.MARKER, page)
        self.assertIn('"P-001"', page)


class ChangesTest(Round):
    """A snapshot in reviews/r2-cto/base/, run from the working folder."""

    def setUp(self):
        super().setUp()
        cwd = os.getcwd()
        os.chdir(self.work)
        self.addCleanup(os.chdir, cwd)
        self.r2 = Path("reviews") / "r2-cto"

    def snapshot(self, *docs):
        code, out = run("snapshot", self.r2, "--doc", *(docs or ["docs"]))
        self.assertEqual(code, 0, out)

    def files(self, *docs):
        docs = [Path(d) for d in docs or ["docs"]]
        return proposals.changes_data(self.r2, docs)["files"]

    def changed(self, *docs):
        return [b for f in self.files(*docs) for b in f["blocks"] if b["ids"]]

    def test_snapshot_copies_with_relative_paths_and_refuses_twice(self):
        code, out = run("snapshot", self.r2, "--doc", self.doc)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip(), f"Snapshot: 1 files in {self.r2 / 'base'}/")
        copy = self.r2 / "base" / "docs" / "a.md"
        self.assertEqual(copy.read_text(), DOC)
        self.doc.write_text("Changed.\n")
        code, out = run("snapshot", self.r2, "--doc", "docs")
        self.assertEqual(code, 1)
        self.assertIn("already exists", out)
        self.assertEqual(copy.read_text(), DOC)

    def test_snapshot_of_a_folder_is_recursive(self):
        (self.work / "docs" / "sub" / "deep").mkdir(parents=True)
        (self.work / "docs" / "sub" / "deep" / "b.md").write_text("# B\n")
        (self.work / "docs" / "notes.txt").write_text("not Markdown\n")
        self.snapshot("docs")
        copied = sorted(
            p.relative_to(self.r2 / "base").as_posix()
            for p in (self.r2 / "base").rglob("*")
            if p.is_file()
        )
        self.assertEqual(copied, ["docs/a.md", "docs/sub/deep/b.md"])

    def test_unchanged_document_has_no_changes(self):
        self.snapshot()
        code, out = run("changes", self.r2, "--doc", "docs")
        self.assertEqual(code, 0, out)
        path = self.r2 / "changes.html"
        self.assertEqual(out.strip(), f"Changes: 0 changes in 0 files -> {path}")
        self.assertEqual(self.files(), [])

    def test_changed_paragraph_is_one_word_diff(self):
        self.snapshot()
        old = "See [the guide](guide.md) and run `make test` before you start."
        new = "See [the manual](manual.md) and run `make check` before you start."
        self.doc.write_text(DOC.replace(old, new))
        [block] = self.changed()
        self.assertEqual((block["kind"], block["ids"]), ("diff", ["C-1"]))
        md = block["md"]
        self.assertIn('<del class="sd-old" data-id="C-1">', md)
        self.assertIn('<ins class="sd-new" data-id="C-1">', md)
        for _, content in marks(md):
            self.assertEqual(content.count("`") % 2, 0, content)
            self.assertEqual(content.count("["), content.count("]"), content)
            self.assertEqual(content.count("("), content.count(")"), content)
        self.assertEqual(strip(md, "ins", "del"), old)
        self.assertEqual(strip(md, "del", "ins"), new)

    def test_changed_mermaid_block_is_replaced(self):
        self.snapshot()
        self.doc.write_text(DOC.replace("A --> B", "A --> C"))
        [block] = self.changed()
        self.assertEqual((block["kind"], block["ids"]), ("replaced", ["C-1"]))
        self.assertTrue(block["md"].startswith("```mermaid"))
        self.assertIn("A --> C", block["md"])
        self.assertIn("A --> B", block["before"])

    def test_inserted_and_deleted_paragraphs(self):
        self.snapshot()
        last = "Last paragraph here. Press <kbd>Ctrl</kbd> to stop.\n"
        text = DOC.replace("- Second item\n", "- Second item\n\nNew paragraph.\n")
        self.doc.write_text(text.replace("\n" + last, ""))
        added, removed = self.changed()
        self.assertEqual(
            added, {"md": "New paragraph.", "ids": ["C-1"], "kind": "added"}
        )
        self.assertEqual(
            removed,
            {
                "md": f'<del class="sd-old" data-id="C-2">{last.strip()}</del>',
                "ids": ["C-2"],
                "kind": "removed",
            },
        )

    def test_new_and_deleted_files(self):
        gone = self.work / "docs" / "old.md"
        gone.write_text("# Old\n\nGone text.\n")
        self.snapshot()
        gone.unlink()
        (self.work / "docs" / "b.md").write_text("# New\n\nBody text.\n")
        files = self.files()
        self.assertEqual(
            [(f["path"], f["status"]) for f in files],
            [("docs/b.md", "added"), ("docs/old.md", "removed")],
        )
        for f in files:
            self.assertEqual({b["kind"] for b in f["blocks"]}, {f["status"]})
        self.assertEqual(files[0]["blocks"][1]["md"], "Body text.")
        self.assertEqual(
            files[1]["blocks"][1]["md"],
            '<del class="sd-old" data-id="C-4">Gone text.</del>',
        )

    def test_ids_follow_doc_order_then_document_order(self):
        other = self.work / "docs" / "z.md"
        other.write_text("One paragraph.\n")
        self.snapshot()
        other.write_text("One changed paragraph.\n")
        text = DOC.replace("# Title", "# Title page").replace("Last", "Final")
        self.doc.write_text(text)
        blocks = self.changed("docs/z.md", "docs/a.md")
        self.assertEqual([b["ids"] for b in blocks], [["C-1"], ["C-2"], ["C-3"]])
        self.assertIn("changed", blocks[0]["md"])
        self.assertIn("page", blocks[1]["md"])
        self.assertIn("Final", blocks[2]["md"])

    def test_unchanged_blocks_are_kept_as_context(self):
        self.snapshot()
        self.doc.write_text(DOC.replace("A --> B", "A --> C"))
        [file] = self.files()
        self.assertEqual(file["status"], "changed")
        self.assertEqual(
            [b for b in file["blocks"] if not b["ids"]],
            [
                {"md": "# Title", "ids": []},
                {
                    "md": "See [the guide](guide.md) and run `make test` before you "
                    "start.",
                    "ids": [],
                },
                {"md": "- First item\n- Second item", "ids": []},
                {
                    "md": "Last paragraph here. Press <kbd>Ctrl</kbd> to stop.",
                    "ids": [],
                },
            ],
        )
        self.assertEqual(len(file["blocks"]), 5)

    def test_written_page_embeds_escaped_changes_data(self):
        self.snapshot()
        self.doc.write_text(DOC.replace("Last paragraph", "Final paragraph"))
        code, out = run("changes", self.r2, "--doc", "docs")
        self.assertEqual(code, 0, out)
        path = self.r2 / "changes.html"
        self.assertEqual(out.strip(), f"Changes: 1 changes in 1 files -> {path}")
        payload = re.search(
            r'<script id="sd-data" type="application/json">(.*?)</script>',
            path.read_text(),
            re.DOTALL,
        )[1]
        self.assertNotIn("<", payload)
        data = json.loads(payload)
        self.assertEqual(data["mode"], "changes")
        self.assertEqual(data["title"], "r2-cto: changes since the snapshot")
        self.assertIsNone(data["api"])
        self.assertTrue(data["storage_key"].endswith("r2-cto:changes"))
        self.assertEqual((data["proposals"], data["decisions"]), ({}, {}))
        self.assertEqual(
            data["changes"]["C-1"],
            {
                "file": "docs/a.md",
                "kind": "diff",
                "summary": "Final paragraph here. Press <kbd>Ctrl</kbd> to stop.",
                "words_delta": 0,
            },
        )

    def test_ids_stay_with_their_changes_across_runs(self):
        self.snapshot()
        text = DOC.replace("# Title", "# Title page")
        self.doc.write_text(text.replace("Last paragraph", "Final paragraph"))
        self.assertEqual([b["ids"] for b in self.changed()], [["C-1"], ["C-2"]])
        # The first change is undone, the second only rewrapped, and a third made.
        text = DOC.replace("Last paragraph here.", "Final paragraph\nhere.")
        self.doc.write_text(text.replace("- First item", "- First entry"))
        blocks = self.changed()
        self.assertEqual([b["ids"] for b in blocks], [["C-3"], ["C-2"]])
        self.assertIn('data-id="C-3"', blocks[0]["md"])
        ids = json.loads((self.r2 / "changes-ids.json").read_text())
        self.assertEqual(sorted(ids.values()), ["C-1", "C-2", "C-3"])
        self.assertEqual([b["ids"] for b in self.changed()], [["C-3"], ["C-2"]])

    def test_same_change_twice_in_a_file_gets_two_ids(self):
        self.snapshot()
        self.doc.write_text(DOC.replace("# Title\n", "# Title\n\nSame.\n\nSame.\n"))
        self.assertEqual([b["ids"] for b in self.changed()], [["C-1"], ["C-2"]])

    def test_changes_without_snapshot_fails(self):
        code, out = run("changes", self.r2, "--doc", "docs")
        self.assertEqual(code, 1)
        self.assertIn("run snapshot first", out)


class ServeTest(Round):
    def setUp(self):
        super().setUp()
        self.server = proposals.make_server(self.round, [], "127.0.0.1", 0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def request(self, path, body=None, headers=None):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(
            self.base + path,
            data=data,
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                return res.status, res.read().decode()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read().decode()

    def test_get_page(self):
        status, page = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn('"api": "/decisions"', page)
        self.assertIn('"P-001"', page)

    def test_get_decisions(self):
        self.decide(P_001={})
        status, body = self.request("/decisions")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["P-001"]["status"], "accepted")

    def test_post_stores_the_record(self):
        status, body = self.request(
            "/decisions/P-004", {"status": "accepted", "option": "b"}
        )
        self.assertEqual(status, 200, body)
        stored = self.decisions()["P-004"]
        self.assertEqual(json.loads(body), stored)
        self.assertEqual((stored["status"], stored["option"]), ("accepted", "b"))
        self.assertRegex(stored["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")
        status, _ = self.request("/decisions/P-004", {"status": "open", "option": None})
        self.assertEqual(status, 200)
        status, _ = self.request("/decisions/P-004", {"note": "keep it general"})
        self.assertEqual(status, 200)
        stored = self.decisions()["P-004"]
        self.assertEqual((stored["status"], stored["option"]), ("open", None))
        self.assertEqual(stored["note"], "keep it general")

    def test_post_rejects_bad_requests(self):
        cases = [
            ("/decisions/P-999", {"status": "accepted"}),
            ("/decisions/P-001", {"status": "maybe"}),
            ("/decisions/P-004", {"status": "accepted", "option": "z"}),
            ("/decisions/P-001", {"status": "accepted", "color": "red"}),
            ("/decisions/P-001", {"note": "x" * 4001}),
        ]
        for path, body in cases:
            with self.subTest(body=body):
                status, reply = self.request(path, body)
                self.assertEqual(status, 400, reply)
                self.assertIn("error", json.loads(reply))
        self.assertFalse((self.round / "decisions.json").exists())

    def test_serves_only_the_local_host_names(self):
        port = self.server.server_port
        status, _ = self.request("/", headers={"Host": f"localhost:{port}"})
        self.assertEqual(status, 200)
        for host in (f"rebound.example:{port}", "127.0.0.1", f"127.0.0.1:{port + 1}"):
            with self.subTest(host=host):
                status, reply = self.request("/", headers={"Host": host})
                self.assertEqual(status, 403, reply)
                status, reply = self.request(
                    "/decisions/P-001", {"status": "accepted"}, {"Host": host}
                )
                self.assertEqual(status, 403, reply)
        self.assertFalse((self.round / "decisions.json").exists())

    def test_post_to_an_applied_record_is_refused(self):
        self.decide(P_001={"applied": True})
        before = (self.round / "decisions.json").read_text()
        status, reply = self.request("/decisions/P-001", {"status": "rejected"})
        self.assertEqual(status, 409)
        self.assertEqual(json.loads(reply), {"error": "already applied"})
        self.assertEqual((self.round / "decisions.json").read_text(), before)

    def test_port_out_of_range_prints_cannot_serve(self):
        code, out = run("serve", self.round, "--port", 65536)
        self.assertEqual(code, 1)
        self.assertIn("error: cannot serve on 127.0.0.1, ports 65536 to 65546", out)


if __name__ == "__main__":
    unittest.main()
