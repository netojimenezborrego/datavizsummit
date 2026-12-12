"""Asistente de la demo con ejecución local.

    python asistente.py

Abre asistente-demo.html en el navegador y le da un botón "Ejecutar" a cada
paso. Solo escucha en 127.0.0.1, exige una clave que se genera al arrancar y
solo ejecuta las acciones de la lista ACTIONS (nunca comandos libres).
Ctrl+C para cerrarlo.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DS = Path(__file__).resolve().parent          # design-system
ROOT = DS.parent                               # raíz del repo
PAGE = DS / "asistente-demo.html"
PY = sys.executable
TOKEN = secrets.token_urlsafe(24)
BASE_COMMIT = "b5e0212"

SLUG = re.compile(r"^[A-Za-z0-9_-]+$")
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
COLOR_KEYS = {"primary", "accent", "highlight", "base", "negative", "positive", "warning"}


class Bad(Exception):
    """Parámetro no válido: se muestra al usuario tal cual."""


# ----------------------------------------------------------------- validación
def slug(p):
    s = str(p.get("client", ""))
    if not SLUG.match(s):
        raise Bad(f"Nombre de cliente no válido: {s!r}")
    if not (DS / "clients" / f"{s}.yaml").exists():
        raise Bad(f"No existe clients/{s}.yaml")
    return s


def path(p, key, must_exist=True, must_not_exist=False):
    raw = str(p.get(key, "")).strip().strip('"').strip("'")
    if not raw:
        raise Bad(f"Falta la ruta ({key}).")
    q = Path(raw)
    if not q.is_absolute():
        raise Bad(f"Usa una ruta completa: {raw}")
    if must_exist and not q.exists():
        raise Bad(f"No existe: {q}")
    if must_not_exist and q.exists():
        raise Bad(f"Ya existe y no la piso: {q}")
    return q


def text(p, key, default=""):
    s = str(p.get(key, default)).strip()
    if not s or len(s) > 200 or "\n" in s:
        raise Bad("Mensaje vacío, con saltos de línea o demasiado largo.")
    return s


# --------------------------------------------------------- acciones internas
def set_colors(p, out):
    s = slug(p)
    colors = p.get("colors") or {}
    if not colors:
        raise Bad("No hay colores que cambiar.")
    f = DS / "clients" / f"{s}.yaml"
    t = f.read_text(encoding="utf-8")
    for k, v in colors.items():
        if k not in COLOR_KEYS or not HEX.match(str(v)):
            raise Bad(f"Color no válido: {k} = {v}")
        rx = re.compile(rf'(?m)^(\s+{k}:\s+)"(#[0-9A-Fa-f]{{6}})"')
        m = rx.search(t)
        if not m:
            raise Bad(f"No encuentro la línea '{k}:' en {f.name}")
        out(f"{k:<10} {m.group(2)}  →  {v.upper()}\n")
        t = rx.sub(lambda m_: f'{m_.group(1)}"{v.upper()}"', t, count=1)
    f.write_text(t, encoding="utf-8", newline="")
    out(f"\nGuardado {f}\n")
    return 0


def open_path(p, out):
    q = path(p, "path")
    if hasattr(os, "startfile"):
        os.startfile(str(q))                    # Windows: abre con su programa
    elif q.is_dir():
        subprocess.Popen(["xdg-open", str(q)])
    else:
        webbrowser.open(q.as_uri())
    out(f"Abierto: {q}\n")
    return 0


def test_path(p, out):
    q = path(p, "path", must_exist=False)
    out(("Existe: " if q.exists() else "No existe (bien): ") + str(q) + "\n")
    return 1 if q.exists() else 0


def copy_item(p, out):
    src = path(p, "src")
    dst_dir = path(p, "dst")
    dst = dst_dir / src.name
    if dst.exists():
        out(f"Ya estaba: {dst}\n")
        return 0
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
    out(f"Copiado {src.name} → {dst_dir}\n")
    return 0


# ------------------------------------------------------- acciones de comandos
def a_build(p):
    return [([PY, "build.py", "--client", slug(p)], DS)]


def a_apply(p):
    return [([PY, "build.py", "--client", slug(p), "--apply", str(path(p, "path"))], DS)]


def a_clean(p):
    argv = [PY, "clean.py", "--client", slug(p), "--report", str(path(p, "report"))]
    mode = p.get("mode")
    if mode == "copy":
        argv += ["--out", str(path(p, "out", must_exist=False, must_not_exist=True))]
    elif mode == "write":
        argv += ["--write"]
    elif mode != "dry":
        raise Bad("Modo de limpieza no válido.")
    if p.get("series"):
        argv += ["--series"]
    keep = str(p.get("keep", "")).split()
    if keep:
        if not all(SLUG.match(k) for k in keep):
            raise Bad("Tipos de visual no válidos.")
        argv += ["--keep-type", *keep]
    return [(argv, DS)]


def a_commit(p):
    steps = []
    if p.get("add"):
        steps.append((["git", "add", "-A"], ROOT))
    steps.append((["git", "commit", "-m", text(p, "msg")], ROOT))
    return steps


ACTIONS = {
    "check_deps":   lambda p: [([PY, "-c", "import yaml, openpyxl; print('OK')"], DS)],
    "install_deps": lambda p: [([PY, "-m", "pip", "install", "-r", "requirements.txt"], DS),
                               ([PY, "-c", "import yaml, openpyxl; print('OK')"], DS)],
    "set_colors":   set_colors,
    "yaml_diff":    lambda p: [(["git", "--no-pager", "diff", f"design-system/clients/{slug(p)}.yaml"], ROOT)],
    "build":        a_build,
    "apply_theme":  a_apply,
    "clean":        a_clean,
    "open":         open_path,
    "test_path":    test_path,
    "copy":         copy_item,
    "git_status":   lambda p: [(["git", "status", "--short"], ROOT)],
    "git_add":      lambda p: [(["git", "add", "-A"], ROOT), (["git", "status", "--short"], ROOT)],
    "git_commit":   a_commit,
    "git_push":     lambda p: [(["git", "push"], ROOT)],
    "git_pull":     lambda p: [(["git", "pull"], ROOT)],
    "git_tag":      lambda p: [(["git", "tag", "-a", "base-demo", BASE_COMMIT, "-m",
                                 "Base antes del ensayo de la demo"], ROOT)],
    "git_push_tag": lambda p: [(["git", "push", "origin", "base-demo"], ROOT)],
    "git_revert":   lambda p: [(["git", "revert", "--no-commit", "base-demo..HEAD"], ROOT)],
}


# ---------------------------------------------------------------- servidor
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"   # sin longitud: el navegador lee a trozos

    def log_message(self, *a):
        pass

    def _host_ok(self):
        host = self.headers.get("Host", "")
        return host in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

    def do_GET(self):
        if not self._host_ok() or self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        html = PAGE.read_text(encoding="utf-8")
        cfg = json.dumps({"token": TOKEN, "root": str(ROOT), "py": PY})
        html = html.replace("</head>", f"<script>window.DVF_API={cfg};</script>\n</head>", 1)
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if not self._host_ok() or self.path != "/api/run" or \
                not secrets.compare_digest(self.headers.get("X-DVF-Token", ""), TOKEN):
            self.send_error(403)
            return
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def out(s):
            try:
                self.wfile.write(s.encode("utf-8"))
                self.wfile.flush()
            except OSError:
                pass

        code = run(req.get("action"), req.get("params") or {}, out)
        out(f"\n__EXIT__ {code}\n")


def run(action, params, out):
    fn = ACTIONS.get(action)
    if not fn:
        out(f"Acción desconocida: {action}\n")
        return 2
    try:
        if action in ("set_colors", "open", "test_path", "copy"):
            return fn(params, out)
        steps = fn(params)
    except Bad as e:
        out(f"✗ {e}\n")
        return 2
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    for argv, cwd in steps:
        shown = ["python" if a == PY else a for a in argv]
        out(f"> {subprocess.list2cmdline(shown)}\n")
        try:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        except FileNotFoundError:
            out(f"✗ No encuentro '{argv[0]}'. ¿Está instalado y en el PATH?\n")
            return 127
        for line in iter(proc.stdout.readline, b""):
            out(line.decode("utf-8", errors="replace"))
        code = proc.wait()
        if code:
            return code
    return 0


def main():
    port = 8765
    while True:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            port += 1
    url = f"http://127.0.0.1:{port}/"
    print(f"Asistente en {url}  (Ctrl+C para cerrar)")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrado.")


if __name__ == "__main__":
    main()
