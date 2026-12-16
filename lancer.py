"""Lance la plateforme Churn Radar en une seule commande :

    python lancer.py              # http://localhost:8000
    python lancer.py --port 9000  # autre port

Au premier lancement (ou après une modification de web/), installe les dépendances
de l'interface et la compile. Prérequis : dépendances Python de requirements.txt et Node.js 20+.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DIST = WEB / "dist" / "index.html"
SOURCES = [WEB / "src", WEB / "public", WEB / "index.html", WEB / "package.json", WEB / "vite.config.ts"]


def latest_change(paths: list[Path]) -> float:
    files = [f for p in paths if p.exists() for f in ([p] if p.is_file() else p.rglob("*")) if f.is_file()]
    return max((f.stat().st_mtime for f in files), default=0.0)


def npm(*args: str) -> None:
    exe = shutil.which("npm")
    if exe is None:
        sys.exit("Node.js est introuvable : installez-le depuis https://nodejs.org (version 20 ou plus).")
    print(f"> npm {' '.join(args)}")
    if subprocess.run([exe, *args], cwd=WEB).returncode != 0:
        sys.exit(f"Échec de « npm {' '.join(args)} ».")


def build_interface() -> None:
    if not (WEB / "node_modules").exists() or latest_change([WEB / "package.json"]) > (WEB / "node_modules").stat().st_mtime:
        npm("install", "--no-fund", "--no-audit")
    if not DIST.exists() or latest_change(SOURCES) > DIST.stat().st_mtime:
        npm("run", "build")
    else:
        print("Interface déjà compilée et à jour.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lance la plateforme Churn Radar.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="ne pas ouvrir le navigateur")
    args = parser.parse_args()

    try:
        import uvicorn  # noqa: F401
    except ImportError:
        sys.exit("Dépendances Python manquantes : lancez « pip install -r requirements.txt ».")

    build_interface()

    url = f"http://localhost:{args.port}"
    print(f"\nChurn Radar démarre sur {url}  (Ctrl+C pour arrêter)\n")
    if not args.no_browser:
        threading.Timer(2.0, webbrowser.open, [url]).start()

    import uvicorn

    sys.path.insert(0, str(ROOT))
    uvicorn.run("api.main:app", host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
