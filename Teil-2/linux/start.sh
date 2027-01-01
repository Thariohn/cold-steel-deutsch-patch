#!/bin/sh
# Inoffizieller Deutsch-Patch fuer Trails of Cold Steel II - Start unter Linux und am Steam Deck
cd "$(dirname "$(readlink -f "$0")")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
    t="Python 3 fehlt auf diesem System. Der Patch kann nicht starten."
    echo "$t"
    kdialog --error "$t" 2>/dev/null || zenity --error --text "$t" 2>/dev/null
    exit 1
fi
if [ ! -f daten/patch.py ] || [ ! -f daten/daten.bin ]; then
    t="Der Ordner 'daten' fehlt. Bitte das ganze Archiv entpacken und den Ordner zusammenlassen."
    echo "$t"
    kdialog --error "$t" 2>/dev/null || zenity --error --text "$t" 2>/dev/null
    exit 1
fi
exec python3 daten/patch.py "$@"
