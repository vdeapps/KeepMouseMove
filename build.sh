#!/usr/bin/env bash
# Construit l'exécutable autonome dist/KeepMouseMove avec PyInstaller.
# PyInstaller est installé dans un environnement virtuel local (.build-venv),
# rien n'est ajouté au Python du système.
set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv .build-venv
.build-venv/bin/pip install --quiet --upgrade pyinstaller
.build-venv/bin/pyinstaller --onefile --clean --noconfirm --name KeepMouseMove \
    --workpath build --specpath build KeepMouseMove.py

echo "Exécutable créé : $(pwd)/dist/KeepMouseMove"
