from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = ROOT / "diet_plan.md"
OUTPUT_DIR = ROOT / "diet_pdfs"
TABLE_SEPARATOR_MARKER = "__TABLE_SEPARATOR__"


def normalize_inline_markdown(text: str) -> str:
    escaped = text.replace("&", "&amp;")
    escaped = escaped.replace("<", "&lt;")
    escaped = escaped.replace(">", "&gt;")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)


def normalize_markdown_line(line: str) -> str:
    stripped = line.rstrip()
    if not stripped:
        return ""

    if stripped.startswith("|") and stripped.endswith("|"):
        raw_cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(set(cell) <= {"-", ":"} for cell in raw_cells):
            return TABLE_SEPARATOR_MARKER
        cells = [normalize_inline_markdown(cell) for cell in raw_cells]
        return " | ".join(cells)

    stripped = stripped.replace("\t", "    ")
    return normalize_inline_markdown(stripped)


def get_bullet_level(line: str) -> tuple[int, str] | None:
    expanded = line.replace("\t", "    ")
    stripped = expanded.lstrip()
    if not stripped.startswith("- "):
        return None

    indent = len(expanded) - len(stripped)
    level = indent // 4
    return level, stripped[2:]


def get_heading(line: str) -> tuple[int, str] | None:
    stripped = line.lstrip()
    if not stripped.startswith("#"):
        return None

    match = re.match(r"^(#{1,4})\s+(.*)$", stripped)
    if not match:
        return None

    return len(match.group(1)), match.group(2)


def is_table_line(line: str) -> bool:
    if not line or get_heading(line) or get_bullet_level(line):
        return False
    if line == TABLE_SEPARATOR_MARKER:
        return False
    return " | " in line


def is_table_separator_line(line: str) -> bool:
    return line == TABLE_SEPARATOR_MARKER


def build_table(table_lines: list[str], styles_map: dict[str, ParagraphStyle]) -> Table:
    raw_rows = [
        [cell.strip() for cell in line.split(" | ")]
        for line in table_lines
        if not is_table_separator_line(line)
    ]
    is_schedule_table = bool(raw_rows and raw_rows[0] == ["Day", "Breakfast", "Lunch", "Dinner"])
    rows: list[list[Paragraph]] = []
    max_cols = 0
    cell_style = styles_map["schedule_table_cell"] if is_schedule_table else styles_map["table_cell"]
    for cells in raw_rows:
        max_cols = max(max_cols, len(cells))
        rows.append([Paragraph(cell, cell_style) for cell in cells])

    normalized_rows: list[list[Paragraph]] = []
    for row in rows:
        padded = row + [Paragraph("", cell_style) for _ in range(max_cols - len(row))]
        normalized_rows.append(padded)

    col_widths = None
    if is_schedule_table:
        col_widths = [20 * mm, 42 * mm, 58 * mm, 58 * mm]

    row_split_range = None
    if len(normalized_rows) > 1:
        row_split_range = (1, len(normalized_rows) - 1)

    table = Table(
        normalized_rows,
        colWidths=col_widths,
        repeatRows=1,
        rowSplitRange=row_split_range,
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9eef5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("LEADING", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#aeb8c2")),
                ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#8b97a3")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]
        )
    )
    return table


def append_markdown_line(story: list, line: str, styles_map: dict[str, ParagraphStyle]) -> None:
    if not line:
        story.append(Spacer(1, 4))
        return

    heading = get_heading(line)
    if heading:
        level, text = heading
        style_key = {1: "title", 2: "heading", 3: "subheading", 4: "minor_heading"}.get(level, "body")
        story.append(Paragraph(text, styles_map[style_key]))
        return

    bullet = get_bullet_level(line)
    if bullet:
        level, text = bullet
        bullet_style = styles_map["bullet"] if level == 0 else styles_map["sub_bullet"]
        story.append(Paragraph(f"• {text}", bullet_style))
        return

    if is_table_line(line):
        story.append(build_table([line], styles_map))
        return

    story.append(Paragraph(line, styles_map["body"]))


def extract_sections(markdown_text: str) -> tuple[list[str], dict[int, list[str]]]:
    breakfast_and_snack: list[str] = []

    breakfast_match = re.search(
        r"## Daily breakfast options\n(.*?)\n## Week 1",
        markdown_text,
        flags=re.S,
    )
    if breakfast_match:
        breakfast_and_snack = [
            normalize_markdown_line(line)
            for line in breakfast_match.group(1).strip().splitlines()
        ]

    week_pattern = re.compile(
        r"## Week (\d)\n(.*?)(?=\n## Week \d\n|\n## Weekly breakfast and snack note|\Z)",
        flags=re.S,
    )
    weeks: dict[int, list[str]] = {}
    for match in week_pattern.finditer(markdown_text):
        week_number = int(match.group(1))
        week_lines = [
            normalize_markdown_line(line)
            for line in match.group(2).strip().splitlines()
        ]
        weeks[week_number] = week_lines

    return breakfast_and_snack, weeks


def normalize_markdown_lines(markdown_text: str) -> list[str]:
    return [normalize_markdown_line(line) for line in markdown_text.splitlines()]


def create_styles_map() -> dict[str, ParagraphStyle]:
    styles = getSampleStyleSheet()

    title_style = styles["Heading1"]
    title_style.spaceAfter = 10

    heading_style = styles["Heading2"]
    heading_style.spaceBefore = 8
    heading_style.spaceAfter = 6

    subheading_style = styles["Heading3"]
    subheading_style.spaceBefore = 6
    subheading_style.spaceAfter = 4

    minor_heading_style = ParagraphStyle(
        "DietMinorHeading",
        parent=styles["Heading4"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=12,
        spaceBefore=5,
        spaceAfter=3,
    )

    body_style = ParagraphStyle(
        "DietBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=12,
        spaceAfter=4,
    )

    bullet_style = ParagraphStyle(
        "DietBullet",
        parent=body_style,
        leftIndent=10,
        firstLineIndent=0,
    )

    sub_bullet_style = ParagraphStyle(
        "DietSubBullet",
        parent=body_style,
        leftIndent=24,
        firstLineIndent=0,
    )

    table_style = ParagraphStyle(
        "DietTable",
        parent=body_style,
        fontName="Courier",
        fontSize=8.2,
        leading=10,
    )

    table_cell_style = ParagraphStyle(
        "DietTableCell",
        parent=body_style,
        fontName="Helvetica",
        fontSize=8.5,
        leading=10,
        spaceAfter=0,
    )

    schedule_table_cell_style = ParagraphStyle(
        "DietScheduleTableCell",
        parent=table_cell_style,
        fontSize=7.6,
        leading=8.6,
    )

    return {
        "title": title_style,
        "heading": heading_style,
        "subheading": subheading_style,
        "minor_heading": minor_heading_style,
        "body": body_style,
        "bullet": bullet_style,
        "sub_bullet": sub_bullet_style,
        "table": table_style,
        "table_cell": table_cell_style,
        "schedule_table_cell": schedule_table_cell_style,
    }


def render_lines(story: list, lines: list[str], styles_map: dict[str, ParagraphStyle]) -> None:
    index = 0
    while index < len(lines):
        line = lines[index]
        if is_table_line(line) or is_table_separator_line(line):
            table_lines: list[str] = []
            while index < len(lines) and (is_table_line(lines[index]) or is_table_separator_line(lines[index])):
                table_lines.append(lines[index])
                index += 1
            story.append(build_table(table_lines, styles_map))
            story.append(Spacer(1, 6))
            continue

        append_markdown_line(story, line, styles_map)
        index += 1


def build_document_pdf(title: str, body_lines: list[str], output_file: Path) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    styles_map = create_styles_map()
    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=title,
    )

    story = [Paragraph(title, styles_map["title"])]
    render_lines(story, body_lines, styles_map)
    doc.build(story)


def build_portion_sizes_pdf() -> None:
    source_file = ROOT / "portion_sizes.md"
    output_file = OUTPUT_DIR / "portion-sizes.pdf"
    markdown_text = source_file.read_text(encoding="utf-8")
    all_lines = normalize_markdown_lines(markdown_text)

    title = "Portion Sizes"
    body_lines = all_lines
    if all_lines and get_heading(all_lines[0]) and get_heading(all_lines[0])[0] == 1:
        title = get_heading(all_lines[0])[1]
        body_lines = all_lines[1:]

    build_document_pdf(title, body_lines, output_file)


def build_week_pdf(week_number: int, intro_lines: list[str], week_lines: list[str]) -> None:
    output_file = OUTPUT_DIR / f"week-{week_number}-diet-plan.pdf"
    styles_map = create_styles_map()
    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"Week {week_number} Diet Plan",
    )

    story = [Paragraph(f"Week {week_number} Diet Plan", styles_map["title"])]
    story.append(Paragraph("Breakfast and snack guide", styles_map["heading"]))
    render_lines(story, intro_lines, styles_map)
    story.append(Spacer(1, 8))
    render_lines(story, week_lines, styles_map)
    doc.build(story)


def main() -> None:
    markdown_text = SOURCE_FILE.read_text(encoding="utf-8")
    intro_lines, weeks = extract_sections(markdown_text)
    if len(weeks) != 4:
        raise SystemExit("Expected to find 4 weekly sections in diet_plan.md")

    for week_number in range(1, 5):
        build_week_pdf(week_number, intro_lines, weeks[week_number])

    build_portion_sizes_pdf()

    print(f"Created weekly diet PDFs and portion sizes PDF in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()