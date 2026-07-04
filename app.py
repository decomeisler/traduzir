"""App web: envie um PDF com fotos de páginas de um documento em inglês e
receba um PDF com a tradução integral e fiel em português do Brasil.

Uso:
    export ANTHROPIC_API_KEY=sk-ant-...
    python app.py
    # abra http://localhost:5000
"""

from __future__ import annotations

import os
import socket
import tempfile
import threading
import uuid
import webbrowser

import anthropic
from flask import Flask, jsonify, render_template, request, send_file

import config
import core
import pdf_output

config.load_env()

MAX_UPLOAD_MB = 32  # limite da API para documentos PDF

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

WORK_DIR = os.path.join(tempfile.gettempdir(), "traduzir-jobs")
os.makedirs(WORK_DIR, exist_ok=True)

# id do trabalho -> estado (dict). App de uso pessoal: estado em memória.
_jobs: dict[str, dict] = {}
_jobs_lock = threading.Lock()


def _run_job(job_id: str, pdf_bytes: bytes, original_name: str) -> None:
    job = _jobs[job_id]

    def on_progress(done: int, total: int, message: str) -> None:
        with _jobs_lock:
            job["done"] = done
            job["total"] = total
            job["message"] = message

    try:
        text = core.translate_pdf(pdf_bytes, on_progress)

        base = os.path.splitext(original_name)[0] or "documento"
        pdf_path = os.path.join(WORK_DIR, f"{job_id}.pdf")
        txt_path = os.path.join(WORK_DIR, f"{job_id}.txt")
        pdf_output.build_pdf(text, pdf_path)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)

        with _jobs_lock:
            job.update(
                status="done",
                message="Tradução concluída.",
                pdf_path=pdf_path,
                txt_path=txt_path,
                download_name=f"{base} (traduzido).pdf",
                download_name_txt=f"{base} (traduzido).txt",
            )
    except Exception as exc:  # noqa: BLE001 — erro vai para a interface
        with _jobs_lock:
            job.update(status="error", message=f"Erro: {exc}")


def _validate_api_key(key: str) -> str | None:
    """Retorna None se a chave funciona; caso contrário, uma mensagem de erro."""
    try:
        anthropic.Anthropic(api_key=key).models.list(limit=1)
        return None
    except anthropic.AuthenticationError:
        return "Chave inválida. Confira se copiou a chave completa (começa com sk-ant-)."
    except Exception as exc:  # noqa: BLE001
        return f"Não foi possível verificar a chave: {exc}"


@app.get("/")
def index():
    return render_template("index.html", max_mb=MAX_UPLOAD_MB, key_ok=config.has_api_key())


@app.post("/config")
def set_api_key():
    key = (request.get_json(silent=True) or {}).get("api_key", "").strip()
    if not key:
        return jsonify(error="Cole a sua chave no campo antes de salvar."), 400
    error = _validate_api_key(key)
    if error:
        return jsonify(error=error), 400
    config.save_api_key(key)
    return jsonify(ok=True)


@app.post("/upload")
def upload():
    if not config.has_api_key():
        return jsonify(error="Antes de traduzir, salve a sua chave da Anthropic na página."), 400

    file = request.files.get("pdf")
    if file is None or not file.filename:
        return jsonify(error="Nenhum arquivo enviado."), 400
    if not file.filename.lower().endswith(".pdf"):
        return jsonify(error="Envie um arquivo PDF."), 400

    pdf_bytes = file.read()
    try:
        total = core.page_count(pdf_bytes)
    except Exception:
        return jsonify(error="O arquivo não é um PDF válido."), 400

    job_id = uuid.uuid4().hex
    with _jobs_lock:
        _jobs[job_id] = {
            "status": "running",
            "done": 0,
            "total": total,
            "message": "Iniciando tradução...",
        }
    threading.Thread(
        target=_run_job, args=(job_id, pdf_bytes, file.filename), daemon=True
    ).start()
    return jsonify(job_id=job_id, total=total)


@app.get("/status/<job_id>")
def status(job_id: str):
    with _jobs_lock:
        job = _jobs.get(job_id)
        if job is None:
            return jsonify(error="Trabalho não encontrado."), 404
        return jsonify(
            status=job["status"],
            done=job["done"],
            total=job["total"],
            message=job["message"],
        )


def _download(job_id: str, path_key: str, name_key: str, mimetype: str):
    with _jobs_lock:
        job = _jobs.get(job_id)
    if job is None or job.get("status") != "done":
        return jsonify(error="Arquivo não disponível."), 404
    return send_file(
        job[path_key],
        as_attachment=True,
        download_name=job[name_key],
        mimetype=mimetype,
    )


@app.get("/download/<job_id>")
def download_pdf(job_id: str):
    return _download(job_id, "pdf_path", "download_name", "application/pdf")


@app.get("/download-txt/<job_id>")
def download_txt(job_id: str):
    return _download(job_id, "txt_path", "download_name_txt", "text/plain")


def _free_port(preferred: int = 8765) -> int:
    """Escolhe uma porta livre. Evita a 5000, ocupada pelo AirPlay no macOS."""
    for port in range(preferred, preferred + 50):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket() as s:  # última alternativa: o sistema escolhe
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


if __name__ == "__main__":
    port = int(os.environ.get("PORT") or 0) or _free_port()
    url = f"http://localhost:{port}"
    print(f"\n  Tradutor de PDF disponível em: {url}")
    print("  Para encerrar, feche esta janela.\n")
    if os.environ.get("TRADUZIR_NO_BROWSER") != "1":
        def _open() -> None:
            try:
                webbrowser.open(url)
            except Exception:  # noqa: BLE001 — sem navegador, o endereço já foi impresso
                pass
        threading.Timer(1.0, _open).start()
    app.run(host="127.0.0.1", port=port, debug=False)
