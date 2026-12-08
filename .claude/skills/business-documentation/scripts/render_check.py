# /// script
# requires-python = ">=3.11"
# dependencies = ["pypdfium2>=5", "pillow>=10.1"]
# ///
"""Check the structure of a walkthrough .docx, then render it for visual review.

1. Structural checks on the .docx XML: every image has alt text, a Heading1
   exists and no heading level is skipped, the document has a title, every
   table has a repeating header row, and no image is wider than the text.
2. Unless --no-pdf: convert the .docx to PDF with LibreOffice in the .docx's
   folder, and render each PDF page to <pages-dir>/p01.png, p02.png, ...

Exit codes: 0 no structural errors; 1 structural errors; 2 the .docx could not
be read, or LibreOffice is missing or failed.

Usage:
    uv run render_check.py <file.docx> [--pages-dir <dir>] [--scale 1.6] [--no-pdf]
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree as ET

import pypdfium2 as pdfium  # type: ignore[import-untyped]

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "dc": "http://purl.org/dc/elements/1.1/",
}
DRAWING_TAGS = {f"{{{NS['wp']}}}inline", f"{{{NS['wp']}}}anchor"}
HEADING_STYLE = re.compile(r"Heading([1-9])")
EMU_PER_TWIP = 635
EMU_PER_MM = 36_000
MAC_SOFFICE = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
SOFFICE_TIMEOUT_S = 180


class CheckError(Exception):
    """The .docx could not be read."""


class RenderError(Exception):
    """LibreOffice is missing or could not convert the .docx."""


@dataclass
class Report:
    info: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def print(self) -> None:
        for level, messages in (
            ("INFO ", self.info),
            ("ERROR", self.errors),
            ("WARN ", self.warnings),
        ):
            for message in messages:
                print(f"{level} {message}")
        verdict = "FAIL" if self.errors else "PASS"
        print(
            f"Verdict: {verdict} (errors: {len(self.errors)}, warnings: {len(self.warnings)})",
            flush=True,
        )


def _w(name: str) -> str:
    return f"{{{NS['w']}}}{name}"


def _text(element: ET.Element) -> str:
    return "".join(t.text or "" for t in element.iter(_w("t"))).strip()


def _text_width_emu(sect: ET.Element | None) -> int | None:
    """Page width minus the left and right margins of a w:sectPr, in EMU."""
    if sect is None:
        return None
    size, margins = sect.find("w:pgSz", NS), sect.find("w:pgMar", NS)
    if size is None or margins is None:
        return None
    try:
        twips = (
            int(size.get(_w("w"), ""))
            - int(margins.get(_w("left"), "0"))
            - int(margins.get(_w("right"), "0"))
        )
    except ValueError:
        return None
    return twips * EMU_PER_TWIP


def _images(element: ET.Element) -> list[ET.Element]:
    """Drawings (wp:inline or wp:anchor) under element that hold a picture."""
    return [
        d for d in element.iter() if d.tag in DRAWING_TAGS and d.find(".//pic:pic", NS) is not None
    ]


def images_with_text_width(body: ET.Element) -> list[tuple[ET.Element, int | None]]:
    """Pair each image with the text width of its section.

    A section's w:sectPr sits in the last paragraph of the section, or at the
    end of w:body for the last section.
    """
    result: list[tuple[ET.Element, int | None]] = []
    pending: list[ET.Element] = []
    for child in body:
        pending.extend(_images(child))
        sect = child.find("w:pPr/w:sectPr", NS)
        if sect is not None:
            width = _text_width_emu(sect)
            result.extend((image, width) for image in pending)
            pending = []
    width = _text_width_emu(body.find("w:sectPr", NS))
    result.extend((image, width) for image in pending)
    return result


def check_images(body: ET.Element, report: Report) -> None:
    images = images_with_text_width(body)
    report.info.append(f"images: {len(images)}")
    for index, (image, text_width) in enumerate(images, start=1):
        doc_pr = image.find("wp:docPr", NS)
        attrs = doc_pr.attrib if doc_pr is not None else {}
        label = f"image {index} '{attrs.get('name', '?')}' (id {attrs.get('id', '?')})"
        if not attrs.get("descr", "").strip():
            report.errors.append(f"{label} has no alt text (wp:docPr descr)")
        extent = image.find("wp:extent", NS)
        cx = int(extent.get("cx", "0")) if extent is not None else 0
        if text_width is not None and cx > text_width:
            report.warnings.append(
                f"{label} is {cx / EMU_PER_MM:.1f} mm wide, wider than the text width "
                f"{text_width / EMU_PER_MM:.1f} mm"
            )


def check_headings(body: ET.Element, report: Report) -> None:
    headings: list[tuple[int, str]] = []
    for paragraph in body.iter(_w("p")):
        style = paragraph.find("w:pPr/w:pStyle", NS)
        match = HEADING_STYLE.fullmatch(style.get(_w("val"), "")) if style is not None else None
        if match:
            headings.append((int(match[1]), _text(paragraph)))
    top_level = [text for level, text in headings if level == 1]
    report.info.append(f"Heading1 paragraphs: {len(top_level)}")
    report.info.extend(f"  - {text or '(empty)'}" for text in top_level)
    if not top_level:
        report.errors.append("no paragraph uses the Heading1 style")
    for (previous, _), (level, text) in pairwise(headings):
        if level > previous + 1:
            report.warnings.append(
                f"heading level skips from Heading{previous} to Heading{level} at '{text}'"
            )


def check_tables(body: ET.Element, report: Report) -> None:
    tables = list(body.iter(_w("tbl")))
    report.info.append(f"tables: {len(tables)}")
    for index, table in enumerate(tables, start=1):
        first_row = table.find("w:tr", NS)
        if first_row is None:
            continue
        header = first_row.find("w:trPr/w:tblHeader", NS)
        if header is None or header.get(_w("val"), "true").lower() in {"0", "false", "off"}:
            cell = first_row.find("w:tc", NS)
            first_cell = _text(cell if cell is not None else first_row)[:40]
            report.warnings.append(
                f"table {index} (first cell '{first_cell}') has no repeating header row "
                "(w:tblHeader)"
            )


def check_title(core: ET.Element | None, report: Report) -> None:
    title = core.find("dc:title", NS) if core is not None else None
    if title is None or not (title.text or "").strip():
        report.errors.append("docProps/core.xml has no dc:title (document title)")


def _read_xml(archive: zipfile.ZipFile, name: str) -> ET.Element | None:
    try:
        # The .docx comes from the local build step, so stdlib parsing is acceptable here.
        return ET.fromstring(archive.read(name))  # noqa: S314
    except KeyError:
        return None


def check_structure(docx: Path) -> Report:
    try:
        with zipfile.ZipFile(docx) as archive:
            document = _read_xml(archive, "word/document.xml")
            core = _read_xml(archive, "docProps/core.xml")
    except (OSError, zipfile.BadZipFile, ET.ParseError) as e:
        raise CheckError(f"cannot read {docx}: {e}") from e
    body = document.find("w:body", NS) if document is not None else None
    if body is None:
        raise CheckError(f"{docx} has no word/document.xml body; is it a Word document?")
    report = Report()
    check_title(core, report)
    check_headings(body, report)
    check_images(body, report)
    check_tables(body, report)
    return report


def find_soffice() -> str | None:
    return str(MAC_SOFFICE) if MAC_SOFFICE.is_file() else shutil.which("soffice")


def convert_to_pdf(soffice: str, docx: Path) -> Path:
    pdf = docx.with_suffix(".pdf")
    pdf.unlink(missing_ok=True)
    # A private profile lets the conversion run while another LibreOffice instance is open.
    with tempfile.TemporaryDirectory(prefix="lo-profile-") as profile:
        command = [
            soffice,
            f"-env:UserInstallation={Path(profile).as_uri()}",
            "--headless",
            "--norestore",
            "--convert-to",
            "pdf",
            "--outdir",
            str(docx.parent),
            str(docx),
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=SOFFICE_TIMEOUT_S, check=False
            )
        except subprocess.TimeoutExpired as e:
            raise RenderError(f"LibreOffice did not finish within {SOFFICE_TIMEOUT_S} s") from e
    if result.returncode != 0 or not pdf.is_file():
        output = (result.stderr or result.stdout).strip()
        raise RenderError(
            f"LibreOffice could not convert {docx.name} (exit {result.returncode}): {output}"
        )
    return pdf


def render_pages(pdf: Path, pages_dir: Path, scale: float) -> int:
    pages_dir.mkdir(parents=True, exist_ok=True)
    for old in pages_dir.glob("p[0-9]*.png"):
        old.unlink()
    with pdfium.PdfDocument(pdf) as document:
        for index in range(len(document)):
            page = document[index]
            page.render(scale=scale).to_pil().save(pages_dir / f"p{index + 1:02d}.png")
            page.close()
        return len(document)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a walkthrough .docx and render it to PDF and page images."
    )
    parser.add_argument("docx", type=Path, help="the .docx to check")
    parser.add_argument(
        "--pages-dir", type=Path, help="folder for page images (default: <docx folder>/pages)"
    )
    parser.add_argument(
        "--scale", type=float, default=1.6, help="page render scale, 1 = 72 dpi (default 1.6)"
    )
    parser.add_argument("--no-pdf", action="store_true", help="run the structural checks only")
    args = parser.parse_args(argv)
    if args.scale <= 0:
        parser.error("--scale must be greater than 0")
    docx: Path = args.docx.resolve()

    print(f"Checking {docx}", flush=True)
    try:
        report = check_structure(docx)
    except CheckError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    report.print()
    status = 1 if report.errors else 0
    if args.no_pdf:
        return status

    soffice = find_soffice()
    if soffice is None:
        print(
            "error: LibreOffice not found; install it with 'brew install --cask libreoffice' "
            "(macOS) or 'sudo apt install libreoffice' (Linux)",
            file=sys.stderr,
        )
        return 2
    pages_dir: Path = (args.pages_dir or docx.parent / "pages").resolve()
    try:
        pdf = convert_to_pdf(soffice, docx)
    except RenderError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    page_count = render_pages(pdf, pages_dir, args.scale)
    print(f"PDF: {pdf}")
    print(f"Pages: {page_count}, rendered to {pages_dir}")
    return status


if __name__ == "__main__":
    sys.exit(main())
