# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1"]
# ///
"""Draw numbered markers and highlight boxes onto copies of clean screenshots.

For every <name>.png in SHOTS_DIR that has a <name>.marks.json beside it, write
OUT_DIR/<name>.png with the boxes and markers drawn; PNGs without marks are
copied. Every output is downscaled to --max-width (never upscaled). Marker and
stroke sizes are given in millimetres at the width the image is shown in the
document, so they look the same on every screenshot: --display-width-mm times
the optional marks.json field "display" (percent of the text width, 10-100,
default 100).

Usage:
    uv run annotate.py <shots_dir> <out_dir>
        [--display-width-mm 267] [--marker-mm 5.2] [--max-width 2400]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

MARKER_FILL = "#d6336c"
MARKER_RING = "white"
MARKER_TEXT = "white"
BOX_COLOUR = "#f59e0b"
RING_MM = 0.45
BOX_STROKE_MM = 0.8
BOX_RADIUS_MM = 1.5
SHADOW_OFFSET_MM = 0.25
SHADOW_BLUR_MM = 0.4
SHADOW_ALPHA = 110
# Marks are drawn at up to 4x size and downscaled, which smooths their edges.
SUPERSAMPLE = 4
SPRITE_MAX_PIXELS = 16_000_000
FONT_PATHS = (
    Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    Path("/Library/Fonts/Arial Bold.ttf"),
    Path("/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    Path("/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
)
LANCZOS = Image.Resampling.LANCZOS


class MarksError(ValueError):
    """A marks.json file is not valid JSON, lacks a field or has a wrong value."""


@dataclass(frozen=True)
class Marker:
    n: int
    x: float
    y: float


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class Marks:
    scale: float
    width: float | None
    display: float
    markers: list[Marker]
    boxes: list[Box]


@dataclass(frozen=True)
class Options:
    display_width_mm: float
    marker_mm: float
    max_width: int
    font_path: Path | None


def warn(message: str) -> None:
    print(f"WARN  {message}", file=sys.stderr)


def _number(
    obj: Mapping[str, object], key: str, path: Path, prefix: str = "", *, positive: bool = False
) -> float:
    field = f"{prefix}{key}"
    if key not in obj:
        raise MarksError(f"{path}: missing field '{field}'")
    value = obj[key]
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise MarksError(f"{path}: field '{field}' must be a number, got {value!r}")
    if positive and value <= 0:
        raise MarksError(f"{path}: field '{field}' must be greater than 0, got {value!r}")
    return float(value)


def _objects(data: Mapping[str, object], key: str, path: Path) -> list[Mapping[str, object]]:
    if key not in data:
        raise MarksError(f"{path}: missing field '{key}' (use [] when there are none)")
    items = data[key]
    if not isinstance(items, list):
        raise MarksError(f"{path}: field '{key}' must be a list")
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise MarksError(f"{path}: field '{key}[{index}]' must be an object")
    return items


def load_marks(path: Path) -> Marks:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise MarksError(f"{path}: not valid JSON ({e})") from e
    if not isinstance(data, dict):
        raise MarksError(f"{path}: the top level must be an object")

    markers = []
    for i, item in enumerate(_objects(data, "markers", path)):
        prefix = f"markers[{i}]."
        n = _number(item, "n", path, prefix, positive=True)
        if not n.is_integer():
            raise MarksError(f"{path}: field '{prefix}n' must be a whole number, got {n}")
        markers.append(
            Marker(int(n), _number(item, "x", path, prefix), _number(item, "y", path, prefix))
        )

    boxes = []
    for i, item in enumerate(_objects(data, "boxes", path)):
        prefix = f"boxes[{i}]."
        boxes.append(
            Box(
                _number(item, "x", path, prefix),
                _number(item, "y", path, prefix),
                _number(item, "w", path, prefix, positive=True),
                _number(item, "h", path, prefix, positive=True),
            )
        )

    width = _number(data, "width", path, positive=True) if "width" in data else None
    display = _number(data, "display", path) if "display" in data else 100.0
    if not 10 <= display <= 100:
        raise MarksError(f"{path}: field 'display' must be between 10 and 100, got {display:g}")
    scale = _number(data, "scale", path, positive=True)
    return Marks(scale, width, display, markers, boxes)


def _supersample(width: int, height: int) -> int:
    # minimal: cap the sprite size so a box around a whole tall screenshot stays within memory
    return max(1, min(SUPERSAMPLE, math.isqrt(SPRITE_MAX_PIXELS // max(1, width * height))))


def _composite(base: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    """Alpha-composite sprite onto base with its top-left at (x, y), clipped to base."""
    left, top = max(x, 0), max(y, 0)
    right, bottom = min(x + sprite.width, base.width), min(y + sprite.height, base.height)
    if right > left and bottom > top:
        base.alpha_composite(
            sprite, dest=(left, top), source=(left - x, top - y, right - x, bottom - y)
        )


def _font(path: Path | None, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if path is None:
        return ImageFont.load_default(size)
    return ImageFont.truetype(str(path), size)


def draw_box(image: Image.Image, box: Box, k: float, px_per_mm: float) -> None:
    stroke = BOX_STROKE_MM * px_per_mm
    # The stroke is centred on the box edge.
    left, top = box.x * k - stroke / 2, box.y * k - stroke / 2
    right, bottom = (box.x + box.w) * k + stroke / 2, (box.y + box.h) * k + stroke / 2
    ox, oy = math.floor(left) - 1, math.floor(top) - 1
    width, height = math.ceil(right) - ox + 1, math.ceil(bottom) - oy + 1
    s = _supersample(width, height)
    sprite = Image.new("RGBA", (width * s, height * s), (0, 0, 0, 0))
    ImageDraw.Draw(sprite).rounded_rectangle(
        ((left - ox) * s, (top - oy) * s, (right - ox) * s, (bottom - oy) * s),
        radius=BOX_RADIUS_MM * px_per_mm * s,
        outline=BOX_COLOUR,
        width=max(1, round(stroke * s)),
    )
    _composite(image, sprite.resize((width, height), LANCZOS), ox, oy)


def draw_marker(
    image: Image.Image, marker: Marker, k: float, px_per_mm: float, opts: Options
) -> None:
    radius = opts.marker_mm * px_per_mm / 2
    # Clamp the centre so the whole circle stays inside the image.
    cx = min(max(marker.x * k, radius), image.width - radius)
    cy = min(max(marker.y * k, radius), image.height - radius)
    ring = RING_MM * px_per_mm
    offset = SHADOW_OFFSET_MM * px_per_mm
    blur = SHADOW_BLUR_MM * px_per_mm
    extent = radius + offset + 3 * blur
    ox, oy = math.floor(cx - extent), math.floor(cy - extent)
    size = math.ceil(2 * extent) + 2
    s = SUPERSAMPLE
    sx, sy, r = (cx - ox) * s, (cy - oy) * s, radius * s

    shadow = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        (sx - r, sy - r + offset * s, sx + r, sy + r + offset * s), fill=(0, 0, 0, SHADOW_ALPHA)
    )
    sprite = shadow.filter(ImageFilter.GaussianBlur(blur * s))
    draw = ImageDraw.Draw(sprite)
    draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=MARKER_RING)
    inner = r - ring * s
    draw.ellipse((sx - inner, sy - inner, sx + inner, sy + inner), fill=MARKER_FILL)
    label = str(marker.n)
    font = _font(opts.font_path, round(2 * r * (0.52 if len(label) == 1 else 0.42)))
    draw.text((sx, sy), label, fill=MARKER_TEXT, font=font, anchor="mm")
    _composite(image, sprite.resize((size, size), LANCZOS), ox, oy)


def _warn_outside(name: str, marks: Marks, css_width: float, css_height: float) -> None:
    for m in marks.markers:
        if not (0 <= m.x <= css_width and 0 <= m.y <= css_height):
            warn(
                f"{name}: marker {m.n} at ({m.x:g}, {m.y:g}) is outside the image "
                f"({css_width:g} x {css_height:g} CSS px)"
            )
    for i, b in enumerate(marks.boxes):
        if b.x < 0 or b.y < 0 or b.x + b.w > css_width or b.y + b.h > css_height:
            warn(
                f"{name}: boxes[{i}] ({b.x:g}, {b.y:g}, {b.w:g} x {b.h:g}) extends outside "
                f"the image ({css_width:g} x {css_height:g} CSS px)"
            )


def process(png: Path, marks: Marks | None, out_dir: Path, opts: Options) -> str:
    with Image.open(png) as src:
        keep_alpha = "A" in src.getbands() or "transparency" in src.info
        image = src.convert("RGBA")
    src_width, src_height = image.size
    factor = min(1.0, opts.max_width / src_width)
    if factor < 1:
        image = image.resize((opts.max_width, max(1, round(src_height * factor))), LANCZOS)
    size_note = f"{src_width}x{src_height}" + (
        f" -> {image.width}x{image.height}" if factor < 1 else ""
    )

    if marks is None:
        note = f"copied, {size_note}"
    else:
        if marks.width is not None and abs(marks.width * marks.scale - src_width) > 1:
            warn(
                f"{png.name}: marks width {marks.width:g} x scale {marks.scale:g} is not the PNG "
                f"width {src_width}; the marks may be misplaced"
            )
        _warn_outside(png.name, marks, src_width / marks.scale, src_height / marks.scale)
        k = marks.scale * factor
        px_per_mm = image.width / (opts.display_width_mm * marks.display / 100)
        for box in marks.boxes:
            draw_box(image, box, k, px_per_mm)
        for marker in marks.markers:
            draw_marker(image, marker, k, px_per_mm, opts)
        note = (
            f"{size_note}, markers: {len(marks.markers)}, boxes: {len(marks.boxes)}, "
            f"marker diameter {opts.marker_mm * px_per_mm:.1f} px"
        )

    (image if keep_alpha else image.convert("RGB")).save(out_dir / png.name, optimize=True)
    return f"{png.name}: {note}"


def parse_args(argv: list[str] | None) -> tuple[Path, Path, Options]:
    parser = argparse.ArgumentParser(
        description="Draw numbered markers and highlight boxes onto screenshots."
    )
    parser.add_argument("shots_dir", type=Path, help="folder with <name>.png and <name>.marks.json")
    parser.add_argument("out_dir", type=Path, help="folder for the annotated PNGs")
    parser.add_argument(
        "--display-width-mm",
        type=float,
        default=267.0,
        help='text width of the document; marks.json "display" scales it (default 267)',
    )
    parser.add_argument(
        "--marker-mm",
        type=float,
        default=5.2,
        help="marker diameter at display width (default 5.2)",
    )
    parser.add_argument(
        "--max-width",
        type=int,
        default=2400,
        help="downscale wider images to this many pixels (default 2400)",
    )
    args = parser.parse_args(argv)
    if args.display_width_mm <= 0 or args.marker_mm <= 0 or args.max_width < 1:
        parser.error("--display-width-mm, --marker-mm and --max-width must be greater than 0")
    shots_dir, out_dir = args.shots_dir.resolve(), args.out_dir.resolve()
    if not shots_dir.is_dir():
        parser.error(f"{shots_dir} is not a folder")
    if out_dir == shots_dir:
        parser.error("out_dir must differ from shots_dir, or the clean screenshots are overwritten")
    font_path = next((p for p in FONT_PATHS if p.is_file()), None)
    if font_path is None:
        warn("no bold font found (Arial, Liberation Sans, DejaVu Sans); using Pillow's default")
    return (
        shots_dir,
        out_dir,
        Options(args.display_width_mm, args.marker_mm, args.max_width, font_path),
    )


def main(argv: list[str] | None = None) -> int:
    shots_dir, out_dir, opts = parse_args(argv)
    pngs = sorted(shots_dir.glob("*.png"))
    if not pngs:
        print(f"error: no .png files in {shots_dir}", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        for png in pngs:
            marks_path = png.parent / f"{png.stem}.marks.json"
            marks = load_marks(marks_path) if marks_path.is_file() else None
            print(process(png, marks, out_dir, opts), flush=True)
    except (MarksError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
