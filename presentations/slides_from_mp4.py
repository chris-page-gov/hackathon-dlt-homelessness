#!/usr/bin/env python3

"""Generate PowerPoint slides from an MP4 and CSV timeline.

Reads a CSV describing slide timestamps and notes, extracts frames from the
referenced MP4 using ffmpeg, and builds a .pptx file with python-pptx.

CSV requirements:
- Columns: slide, timestamp, notes. Titles column optional.
- timestamp supports HH:MM:SS or MM:SS.
"""
from __future__ import annotations

import argparse
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from pptx import Presentation
from pptx.util import Inches


@dataclass
class SlidePlan:
    slide_number: int
    timestamp_label: str
    seconds: float
    notes: str
    title: str | None = None


TIMESTAMP_RE = re.compile(r"^(?:(?P<h>\d{1,2}):)?(?P<m>\d{1,2}):(?P<s>\d{1,2})$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a PowerPoint from a video and CSV timeline.")
    parser.add_argument("video", type=Path, help="Path to the source MP4 video")
    parser.add_argument("csv", type=Path, help="Path to the CSV describing slides and timestamps")
    parser.add_argument("output", type=Path, help="Destination path for generated .pptx")
    return parser.parse_args()


def require_cli(tool: str) -> None:
    if shutil.which(tool) is None:
        raise SystemExit(f"Required dependency '{tool}' is not available on PATH")


def parse_timestamp(value: str) -> float:
    value = value.strip()
    match = TIMESTAMP_RE.match(value)
    if not match:
        raise ValueError(f"Unsupported timestamp format: '{value}'. Use MM:SS or HH:MM:SS.")
    hours = int(match.group('h') or 0)
    minutes = int(match.group('m'))
    seconds = int(match.group('s'))
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"Timestamp out of range: '{value}'")
    return hours * 3600 + minutes * 60 + seconds


def load_plan(csv_path: Path) -> list[SlidePlan]:
    with csv_path.open(newline='', encoding='utf-8') as fp:
        reader = csv.DictReader(fp)
        if reader.fieldnames is None:
            raise ValueError("CSV missing header row")
        columns = {name.lower(): name for name in reader.fieldnames}
        for required in ("slide", "timestamp", "notes"):
            if required not in columns:
                raise ValueError(f"CSV missing required column '{required}'")

        plans: list[SlidePlan] = []
        for idx, row in enumerate(reader, start=2):
            try:
                number = int(row[columns["slide"]])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Row {idx}: invalid slide number") from exc
            try:
                seconds = parse_timestamp(row[columns["timestamp"]])
            except KeyError as exc:
                raise ValueError(f"Row {idx}: missing timestamp") from exc
            except ValueError as exc:
                raise ValueError(f"Row {idx}: {exc}") from exc
            notes = (row.get(columns["notes"], "") or "").strip()
            title = None
            if "title" in columns:
                title = (row.get(columns["title"], "") or "").strip() or None
            plans.append(SlidePlan(number, row[columns["timestamp"]].strip(), seconds, notes, title))
    plans.sort(key=lambda p: p.seconds)
    return plans


def ffprobe_duration(video_path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Unable to determine video duration via ffprobe")
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RuntimeError("ffprobe returned non-numeric duration") from exc


def extract_frame(video: Path, timestamp: str, destination: Path) -> None:
    command = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        timestamp,
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(destination),
    ]
    subprocess.run(command, check=True)


def build_presentation(plans: Iterable[SlidePlan], images: Iterable[Path], output: Path) -> None:
    presentation = Presentation()
    picture_layout = presentation.slide_layouts[5]  # title-only layout
    slide_width = presentation.slide_width
    top_margin = Inches(1.5)
    side_margin = Inches(0.5)

    for plan, image_path in zip(plans, images, strict=True):
        slide = presentation.slides.add_slide(picture_layout)
        title_shape = slide.shapes.title
        if title_shape is not None:
            title_shape.text = plan.title or f"Slide {plan.slide_number}"
        picture_width = slide_width - side_margin * 2
        slide.shapes.add_picture(str(image_path), side_margin, top_margin, width=picture_width)
        notes_frame = slide.notes_slide.notes_text_frame
        notes_frame.text = plan.notes or ""
        if plan.notes:
            notes_frame.add_paragraph().text = f"Timestamp: {plan.timestamp_label}"

    presentation.save(output)


def main() -> None:
    args = parse_args()
    video_path: Path = args.video.expanduser().resolve()
    csv_path: Path = args.csv.expanduser().resolve()
    output_path: Path = args.output.expanduser().resolve()

    if not video_path.exists():
        raise SystemExit(f"Video not found: {video_path}")
    if not csv_path.exists():
        raise SystemExit(f"CSV not found: {csv_path}")
    if output_path.suffix.lower() != ".pptx":
        output_path = output_path.with_suffix(".pptx")

    require_cli("ffmpeg")
    require_cli("ffprobe")

    plans = load_plan(csv_path)
    if not plans:
        raise SystemExit("No slides defined in CSV")

    duration = ffprobe_duration(video_path)
    for plan in plans:
        if plan.seconds > duration:
            raise SystemExit(
                f"Timestamp {plan.timestamp_label} for slide {plan.slide_number} exceeds video duration ({duration:.2f}s)"
            )

    with tempfile.TemporaryDirectory(prefix="slides_from_mp4_") as tmp:
        tmpdir = Path(tmp)
        image_paths: list[Path] = []
        for plan in plans:
            filename = f"slide_{plan.slide_number:04d}.png"
            image_path = tmpdir / filename
            extract_frame(video_path, plan.timestamp_label, image_path)
            image_paths.append(image_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        build_presentation(plans, image_paths, output_path)

    print(f"Presentation created at {output_path}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as err:
        sys.exit(f"ffmpeg error: {err}")
    except Exception as exc:  # pylint: disable=broad-except
        sys.exit(str(exc))
