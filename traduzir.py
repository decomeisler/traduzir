#!/usr/bin/env python3
"""Uso pela linha de comando, sem interface web.

    export ANTHROPIC_API_KEY=sk-ant-...
    python traduzir.py documento.pdf                  # gera "documento (traduzido).pdf"
    python traduzir.py documento.pdf -o saida.pdf
"""

from __future__ import annotations

import argparse
import os
import sys

import config
import core
import pdf_output

config.load_env()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Traduz um PDF em inglês (inclusive páginas fotografadas) para português do Brasil."
    )
    parser.add_argument("entrada", help="PDF em inglês")
    parser.add_argument("-o", "--saida", help="caminho do PDF traduzido")
    args = parser.parse_args()

    if not config.has_api_key():
        key = input("Cole a sua chave da Anthropic (sk-ant-...): ").strip()
        if not key:
            print("Erro: é preciso informar a chave da API.", file=sys.stderr)
            return 1
        config.save_api_key(key)

    with open(args.entrada, "rb") as f:
        pdf_bytes = f.read()

    saida = args.saida or f"{os.path.splitext(args.entrada)[0]} (traduzido).pdf"

    def on_progress(done: int, total: int, message: str) -> None:
        print(f"[{done}/{total}] {message}")

    texto = core.translate_pdf(pdf_bytes, on_progress)
    pdf_output.build_pdf(texto, saida)

    txt = os.path.splitext(saida)[0] + ".txt"
    with open(txt, "w", encoding="utf-8") as f:
        f.write(texto)

    print(f"\nPDF traduzido: {saida}")
    print(f"Texto puro:    {txt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
