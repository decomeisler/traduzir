"""Gera o PDF final em português a partir do texto traduzido com marcadores de página."""

from __future__ import annotations

import os

from fpdf import FPDF

from core import PAGE_MARKER_RE

_FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", None),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]

# Substituições para quando só há fontes latin-1 disponíveis
_LATIN1_FALLBACK = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "--", "…": "...", " ": " ",
    "•": "-",
})


class _TranslatedPDF(FPDF):
    def __init__(self) -> None:
        super().__init__(format="A4")
        self.set_margins(20, 20, 20)
        self.set_auto_page_break(True, margin=20)
        self.unicode_ok = False
        for regular, bold in _FONT_CANDIDATES:
            if os.path.exists(regular):
                self.add_font("Doc", "", regular)
                self.add_font("Doc", "B", bold if bold and os.path.exists(bold) else regular)
                self.unicode_ok = True
                break
        self.family = "Doc" if self.unicode_ok else "helvetica"

    def _sanitize(self, text: str) -> str:
        if self.unicode_ok:
            return text
        return text.translate(_LATIN1_FALLBACK).encode("latin-1", "replace").decode("latin-1")

    def header(self) -> None:
        pass

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font(self.family, "", 8)
        self.set_text_color(130, 130, 130)
        self.cell(0, 10, str(self.page_no()), align="C")
        self.set_text_color(0, 0, 0)

    def page_label(self, text: str) -> None:
        self.set_font(self.family, "B", 10)
        self.set_text_color(90, 90, 90)
        self.cell(0, 8, self._sanitize(text), new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def heading(self, text: str) -> None:
        self.set_font(self.family, "B", 13)
        self.multi_cell(0, 7, self._sanitize(text))
        self.ln(1)

    def paragraph(self, text: str) -> None:
        self.set_font(self.family, "", 11)
        self.multi_cell(0, 6, self._sanitize(text))
        self.ln(2)


def build_pdf(translated_text: str, output_path: str) -> None:
    """Constrói o PDF em português. Cada marcador '=== PÁGINA n ===' inicia uma nova página."""
    pdf = _TranslatedPDF()
    started = False
    paragraph_lines: list[str] = []

    def flush() -> None:
        nonlocal paragraph_lines
        if paragraph_lines:
            pdf.paragraph("\n".join(paragraph_lines))
            paragraph_lines = []

    for line in translated_text.splitlines():
        marker = PAGE_MARKER_RE.match(line.strip())
        if marker:
            flush()
            pdf.add_page()
            started = True
            pdf.page_label(f"— Página {marker.group(1)} do documento original —")
            continue
        if not started:
            pdf.add_page()
            started = True
        stripped = line.strip()
        if not stripped:
            flush()
        elif stripped.startswith("## "):
            flush()
            pdf.heading(stripped[3:].strip())
        else:
            paragraph_lines.append(line.rstrip())
    flush()

    if not started:  # texto vazio: gera PDF com aviso
        pdf.add_page()
        pdf.paragraph("[Nenhum texto foi extraído do documento.]")

    pdf.output(output_path)
