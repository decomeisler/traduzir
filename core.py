"""Pipeline de tradução: PDF em inglês (páginas escaneadas/fotografadas)
-> transcrição integral + tradução fiel para português do Brasil.

O PDF é dividido em blocos de páginas; cada bloco é enviado ao Claude como
documento PDF (a API lê tanto o texto quanto a imagem de cada página, então
funciona para fotos/digitalizações). A resposta traz o texto traduzido com
marcadores de página que o gerador de PDF usa para montar o documento final.
"""

from __future__ import annotations

import io
import os
import re
from base64 import standard_b64encode
from typing import Callable

import fitz  # PyMuPDF
from anthropic import Anthropic

MODEL = os.environ.get("TRADUZIR_MODEL", "claude-opus-4-8")
PAGES_PER_CHUNK = int(os.environ.get("TRADUZIR_PAGES_PER_CHUNK", "6"))
PAGE_MARKER = "=== PÁGINA {n} ==="
PAGE_MARKER_RE = re.compile(r"^===\s*P[ÁA]GINA\s+(\d+)\s*===\s*$", re.IGNORECASE)

SYSTEM_PROMPT = """\
Você é um tradutor profissional especializado em transcrição e tradução de documentos.

Você receberá um PDF contendo páginas (possivelmente fotografadas ou escaneadas) de um documento em inglês. Sua tarefa, para CADA página, na ordem:

1. Ler e transcrever integralmente todo o texto visível da página — incluindo títulos, subtítulos, notas de rodapé, legendas, cabeçalhos, rodapés, texto em tabelas e texto dentro de figuras.
2. Traduzir o texto transcrito para o português do Brasil de forma fidedigna: preserve o significado exato, o tom, o registro (formal/informal) e a terminologia técnica do original. Não resuma, não omita nem acrescente nada.

Regras de formatação da saída:
- Para cada página, comece com uma linha contendo exatamente: === PÁGINA {número} === (use o número real da página informado na mensagem).
- Preserve a estrutura do original: parágrafos separados por linha em branco; títulos em linha própria prefixados com "## "; itens de lista prefixados com "- " ou numeração; tabelas reproduzidas como linhas de texto com colunas separadas por " | ".
- Mantenha no original (sem traduzir): nomes próprios, endereços, códigos, números de documentos, e-mails e URLs.
- Se um trecho estiver ilegível, escreva [trecho ilegível]. Se a página estiver em branco ou contiver apenas imagem sem texto, escreva [página sem texto legível].
- Sua resposta deve conter APENAS o texto traduzido com os marcadores de página — sem comentários, explicações ou observações suas.
"""


def _client() -> Anthropic:
    return Anthropic()


def page_count(pdf_bytes: bytes) -> int:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return doc.page_count


def split_pdf(pdf_bytes: bytes, chunk_size: int = PAGES_PER_CHUNK) -> list[tuple[int, int, bytes]]:
    """Divide o PDF em blocos. Retorna lista de (primeira_página, última_página, bytes_do_bloco),
    com numeração de páginas começando em 1."""
    chunks: list[tuple[int, int, bytes]] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        total = doc.page_count
        for start in range(0, total, chunk_size):
            end = min(start + chunk_size, total)
            part = fitz.open()
            part.insert_pdf(doc, from_page=start, to_page=end - 1)
            buf = io.BytesIO()
            part.save(buf)
            part.close()
            chunks.append((start + 1, end, buf.getvalue()))
    return chunks


def translate_chunk(client: Anthropic, chunk_bytes: bytes, first: int, last: int, total: int) -> str:
    """Envia um bloco de páginas ao Claude e retorna o texto traduzido."""
    pages = ", ".join(str(n) for n in range(first, last + 1))
    user_text = (
        f"Este PDF contém as páginas {first} a {last} (de um total de {total}) do documento. "
        f"Transcreva e traduza integralmente cada uma delas para o português do Brasil, "
        f"usando os marcadores === PÁGINA n === com os números reais: {pages}."
    )
    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": standard_b64encode(chunk_bytes).decode("ascii"),
                        },
                    },
                    {"type": "text", "text": user_text},
                ],
            }
        ],
    ) as stream:
        message = stream.get_final_message()

    if message.stop_reason == "refusal":
        raise RuntimeError("A API recusou o processamento deste trecho do documento.")
    if message.stop_reason == "max_tokens":
        raise RuntimeError(
            "A tradução deste bloco excedeu o limite de saída. "
            "Reduza TRADUZIR_PAGES_PER_CHUNK e tente novamente."
        )
    return "".join(block.text for block in message.content if block.type == "text").strip()


def translate_pdf(
    pdf_bytes: bytes,
    on_progress: Callable[[int, int, str], None] | None = None,
) -> str:
    """Traduz o PDF inteiro. Retorna o texto completo traduzido, com marcadores de página.

    on_progress(páginas_concluídas, total_de_páginas, mensagem) é chamado a cada etapa.
    """
    client = _client()
    chunks = split_pdf(pdf_bytes)
    total = page_count(pdf_bytes)
    parts: list[str] = []
    done = 0
    for first, last, chunk_bytes in chunks:
        if on_progress:
            on_progress(done, total, f"Traduzindo páginas {first} a {last} de {total}...")
        parts.append(translate_chunk(client, chunk_bytes, first, last, total))
        done = last
        if on_progress:
            on_progress(done, total, f"Páginas {first} a {last} concluídas.")
    return "\n\n".join(parts)
