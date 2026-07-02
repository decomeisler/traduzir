# Tradutor de PDF — Inglês → Português do Brasil

Aplicativo que recebe um PDF com fotos ou digitalizações de páginas de qualquer documento em inglês, transcreve integralmente o texto e devolve um **PDF com a tradução fiel em português do Brasil** (e também um `.txt` com o texto puro).

A leitura das páginas (OCR) e a tradução são feitas pelo **Claude** (API da Anthropic), que lê tanto o texto quanto a imagem de cada página — por isso funciona com páginas fotografadas, escaneadas ou PDFs comuns.

## Requisitos

- Python 3.10+
- Uma chave da API da Anthropic ([console.anthropic.com](https://console.anthropic.com))

## Instalação

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # sua chave
```

## Como usar

### Interface web (recomendado)

```bash
python app.py
```

Abra <http://localhost:5000>, arraste o PDF e acompanhe o progresso. Ao final, baixe o PDF traduzido (e o `.txt`, se quiser).

### Linha de comando

```bash
python traduzir.py documento.pdf
# gera "documento (traduzido).pdf" e "documento (traduzido).txt"
```

## Como funciona

1. O PDF é dividido em blocos de páginas (padrão: 6 por bloco).
2. Cada bloco é enviado ao modelo `claude-opus-4-8`, com instruções para transcrever **todo** o texto de cada página e traduzi-lo fielmente para o português do Brasil — sem resumir, omitir ou acrescentar nada. Nomes próprios, códigos, e-mails e URLs são mantidos no original.
3. O texto traduzido volta com marcadores `=== PÁGINA n ===`, usados para montar o PDF final: cada página do original vira uma página no PDF traduzido, com indicação da página de origem.

## Configurações opcionais (variáveis de ambiente)

| Variável | Padrão | Descrição |
|---|---|---|
| `ANTHROPIC_API_KEY` | — | **Obrigatória.** Sua chave da API da Anthropic. |
| `TRADUZIR_MODEL` | `claude-opus-4-8` | Modelo usado na tradução. |
| `TRADUZIR_PAGES_PER_CHUNK` | `6` | Páginas enviadas por chamada. Diminua se as páginas tiverem muito texto. |
| `PORT` | `5000` | Porta do servidor web. |

## Limites

- Arquivo de até **32 MB** (limite da API para PDFs). Se o seu arquivo for maior, reduza a resolução das fotos ou divida o PDF.
- Documentos longos levam alguns minutos — o progresso é mostrado na tela.
- Trechos ilegíveis nas fotos são marcados como `[trecho ilegível]` na tradução.
