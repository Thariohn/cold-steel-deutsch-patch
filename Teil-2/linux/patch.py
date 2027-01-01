#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inoffizieller Deutsch-Patch fuer Trails of Cold Steel II - Linux und Steam Deck.
Gleiche Aenderungsdaten und gleiche Sicherung wie die Windows-Version. Nur Python-Bordmittel.
  patch.py                          Fenster (kdialog, zenity) oder Abfrage im Terminal
  patch.py --installieren [Ordner]  ohne Rueckfrage, uebersetzt alles
           --nur=dialoge,menues,beschreibungen,buecher,hilfe   dazu: nur diese Bereiche
  patch.py --entfernen [Ordner]
  patch.py --terminal               Abfrage im Terminal, wartet am Ende auf Enter"""
import os, sys, re, glob, zlib, shutil, hashlib, subprocess
HIER = os.path.dirname(os.path.abspath(__file__))
TITEL = 'Trails of Cold Steel II – Inoffizieller Deutsch-Patch'
APPID = '748490'; SICHERUNG = 'Deutsch-Patch-Sicherung'; LISTE = 'installiert.txt'
# Was uebersetzt werden soll. Die Reihenfolge entspricht der Gruppennummer in den Aenderungsdaten (1 bis 5).
BEREICHE = [('dialoge', 'Dialoge, Auswahlmöglichkeiten und Untertitel'), ('menues', 'Menüs, Meldungen und Einblendungen'),
            ('beschreibungen', 'Beschreibungen (Gegenstände, Arts, Quests, Monster, Figuren)'), ('buecher', 'Bücher im Notizbuch'), ('hilfe', 'Hilfeseiten')]
ALLE = [b[0] for b in BEREICHE]; KENNUNG = 'auswahl='

class Meldung(Exception): pass

# ---------- Dateien (Linux unterscheidet Gross- und Kleinschreibung, das Spiel nicht) ----------
def pfad(basis, rel):
    p = basis
    for t in rel.replace('\\', '/').split('/'):
        q = os.path.join(p, t)
        if not os.path.lexists(q) and os.path.isdir(p):
            for n in os.listdir(p):
                if n.lower() == t.lower(): q = os.path.join(p, n); break
        p = q
    return p
def lies(f):
    with open(f, 'rb') as h: return h.read()
def schreib(f, b):
    os.makedirs(os.path.dirname(f), exist_ok=True); t = f + '.neu'
    with open(t, 'wb') as h: h.write(b); h.flush(); os.fsync(h.fileno())
    if os.path.exists(f): shutil.copymode(f, t)
    os.replace(t, f)
def summe(b): return hashlib.sha256(b).hexdigest().upper()

# ---------- Aenderungsdaten ----------
class Eintrag: pass
def laden():
    d = zlib.decompress(lies(os.path.join(HIER, 'daten.bin')), -15)
    if d[:4] != b'DEP2': raise Meldung('Die Patch-Datei ist beschädigt. Bitte neu herunterladen.')
    p = 8; r = []
    def zahl():
        nonlocal p
        v = s = 0
        while True:
            c = d[p]; p += 1; v |= (c & 127) << s
            if c < 128: return v
            s += 7
    def text():
        nonlocal p
        n = zahl(); p += n; return d[p-n:p].decode('utf-8')
    for _ in range(int.from_bytes(d[4:8], 'little')):
        e = Eintrag(); e.ersetzt = d[p] & 1 == 1; e.gruppe = d[p] >> 1; p += 1; e.quelle = text(); e.ziel = text()
        e.hq = d[p:p+32].hex().upper(); e.hz = d[p+32:p+64].hex().upper(); p += 64; zahl(); e.laenge = zahl(); e.ops = []
        for _ in range(zahl()):
            x = zahl()
            if x & 1: e.ops.append((zahl(), x >> 1))
            else: e.ops.append(d[p:p + (x >> 1)]); p += x >> 1
        r.append(e)
    return r
def bauen(e, q):
    if e.hq == e.hz: return q
    b = b''.join(q[o[0]:o[0]+o[1]] if isinstance(o, tuple) else o for o in e.ops)
    if len(b) != e.laenge or summe(b) != e.hz: raise Meldung('Interner Fehler beim Erzeugen von ' + e.ziel + '. Es wurde nichts verändert.')
    return b

def deutsch(e, wahl): return e.gruppe == 0 or ALLE[e.gruppe - 1] in wahl
def englisch(e, q):
    """Abgewaehlte Datei: das englische Original. Nur der Name der Hilfebilder wird angepasst, weil die deutsche EXE sie unter I_NOTE_HILF sucht."""
    return q if '\\D3D11_de\\' in e.ziel else q.replace(b'I_NOTE_HELP', b'I_NOTE_HILF')
def auswahl_lesen(s):
    t = [x.strip().lower() for x in re.split('[,;]', s) if x.strip()]
    if not t or any(x not in ALLE for x in t): raise Meldung('Unbekannte Auswahl. Möglich sind: ' + ','.join(ALLE))
    return [x for x in ALLE if x in t]

# ---------- Einbauen und Entfernen ----------
def auswahl(g):
    """Auswahl beim letzten Einbau. Aeltere Versionen des Patches haben immer alles uebersetzt."""
    f = pfad(g, SICHERUNG + '/' + LISTE)
    if os.path.isfile(f):
        for z in lies(f).decode('utf-8-sig').splitlines():
            if z.startswith(KENNUNG):
                try: return auswahl_lesen(z[len(KENNUNG):])
                except Meldung: pass
    return ALLE
def stand(g):
    f = pfad(g, SICHERUNG + '/' + LISTE); d = {}
    if os.path.isfile(f):
        for z in lies(f).decode('utf-8-sig').splitlines():
            t = z.split('|')
            if len(t) == 2 and '..' not in t[1] and t[1][:1] not in ('/', '\\') and ':' not in t[1]: d[t[1]] = t[0]
    return d
def installiert(g): return os.path.isfile(pfad(g, SICHERUNG + '/' + LISTE))
def ist_spiel(g): return bool(g) and os.path.isfile(pfad(g, 'bin/Win32/ed8_2_PC_US.exe')) and os.path.isdir(pfad(g, 'data/text/dat_us'))
def pruefen(g):
    if not ist_spiel(g): raise Meldung('In diesem Ordner liegt kein Trails of Cold Steel II. Gesucht ist der Ordner, in dem Sen2Launcher.exe liegt.')
    for f in glob.glob('/proc/[0-9]*/cmdline'):
        try: c = lies(f)
        except OSError: continue
        if re.search(rb'(?i)[\\/](ed8_2_pc_us|ed8_2_pc_de|ed8_2_pc_jp|sen2launcher)\.exe(\0|$)', c): raise Meldung('Bitte zuerst das Spiel und den Launcher schließen.')
def einbauen(g, wahl=ALLE):
    if not wahl: raise Meldung('Bitte wähle mindestens einen Bereich aus.')
    pruefen(g); E = laden(); st = stand(g); neu = []; orig = {}
    # Zuerst alles im Speicher erzeugen und pruefen. Geschrieben wird erst, wenn jede Datei stimmt.
    for e in E:
        f = pfad(g, e.quelle)
        if not os.path.isfile(f): raise Meldung('Es fehlt eine Spieldatei: ' + e.quelle + '\nBitte lass Steam die Spieldateien prüfen. Es wurde nichts verändert.')
        b = lies(f); h = summe(b)
        if h != e.hq:
            s = pfad(g, SICHERUNG + '/' + e.quelle)
            if st.get(e.quelle) == h and os.path.isfile(s): b = lies(s); h = summe(b)
        if h != e.hq: raise Meldung('Diese Datei ist nicht das Original der Steam-Version: ' + e.quelle + '\nMöglicherweise ist schon ein anderer Mod installiert. Lass Steam die Spieldateien prüfen und versuche es dann noch einmal. Es wurde nichts verändert.')
        if e.ersetzt: orig[e.ziel] = b
        neu.append((e, bauen(e, b) if deutsch(e, wahl) else englisch(e, b)))
    braucht = sum(len(b) for _, b in neu) + sum(map(len, orig.values()))
    if shutil.disk_usage(g).free < braucht + (20 << 20): raise Meldung('Zu wenig freier Speicher. Nötig sind rund %d MB. Es wurde nichts verändert.' % ((braucht >> 20) + 20))
    for z, b in orig.items(): schreib(pfad(g, SICHERUNG + '/' + z), b)
    for e, b in neu: st[e.ziel] = e.hz if deutsch(e, wahl) else summe(b)
    schreib(pfad(g, SICHERUNG + '/' + LISTE), (KENNUNG + ';'.join(wahl) + '\r\n' + '\r\n'.join(h + '|' + z for z, h in st.items())).encode('utf-8'))
    for e, b in neu: schreib(pfad(g, e.ziel), b)
    t = 'Fertig! Der inoffizielle Deutsch-Patch ist installiert.\n\n'
    rest = [n for k, n in BEREICHE if k not in wahl]; rest = '\n\nEnglisch bleibt wie gewünscht:\n' + '\n'.join(rest) if rest else ''
    if sprache(g, 'German'): return t + 'Die Sprache steht jetzt auf Deutsch. Starte das Spiel wie gewohnt.' + rest
    return t + 'Starte das Spiel. Im Launcher muss unter "Language" der Eintrag "German" stehen. Ist dort etwas anderes gewählt, stelle es um.' + rest
def ist_neu(z): return '\\dat_de\\' in z or '\\D3D11_de\\' in z or '\\I_NOTE_HILF' in z or z.endswith('\\I_HILF_DE.pkg') or z.lower().endswith('ed8_2_pc_de.exe')
def entfernen(g):
    pruefen(g)
    if not installiert(g): raise Meldung('Der inoffizielle Deutsch-Patch ist in diesem Ordner nicht installiert.')
    st = stand(g); rest = []; si = lambda z: pfad(g, SICHERUNG + '/' + z)
    for z in st:
        if not os.path.isfile(si(z)) and os.path.isfile(pfad(g, z)) and not ist_neu(z):
            raise Meldung('Die Sicherung ist unvollständig: ' + z + '\nLass Steam die Spieldateien prüfen. Es wurde nichts verändert.')
    ordner = set()
    for z, h in st.items():
        f = pfad(g, z); s = si(z); ordner.add(os.path.dirname(f)); da = os.path.isfile(s)
        if not os.path.isfile(f):
            if da: schreib(f, lies(s))
            continue
        ist = summe(lies(f))
        if ist != h:                      # inzwischen von Steam oder von Hand geaendert
            if not da or ist != summe(lies(s)): rest.append(z)
            continue
        if da: schreib(f, lies(s))
        else: os.remove(f)
    for d in ordner:
        if d.endswith(('dat_de', 'D3D11_de')) and os.path.isdir(d) and not os.listdir(d): os.rmdir(d)
    for z in list(st) + [LISTE]:
        if os.path.isfile(si(z)): os.remove(si(z))
    for d in ('data/fonts', 'data', 'bin/Win32', 'bin', ''):
        o = pfad(g, SICHERUNG + '/' + d) if d else pfad(g, SICHERUNG)
        if os.path.isdir(o) and not os.listdir(o): os.rmdir(o)
    sprache(g, 'English', nur='German')
    t = 'Der inoffizielle Deutsch-Patch ist entfernt, das Spiel ist wieder im Original.'
    if rest: t += '\nDiese Dateien wurden seit dem Einbau geändert und deshalb nicht angefasst:\n' + '\n'.join(rest[:8]) + ('\n... und %d weitere' % (len(rest) - 8) if len(rest) > 8 else '')
    return t

# ---------- Steam ----------
def bibliotheken():
    h = os.path.expanduser('~'); r = []
    basis = [h + '/.local/share/Steam', h + '/.steam/steam', h + '/.steam/root', h + '/.steam/debian-installation',
             h + '/.var/app/com.valvesoftware.Steam/.local/share/Steam', h + '/.var/app/com.valvesoftware.Steam/data/Steam', h + '/snap/steam/common/.local/share/Steam']
    for b in basis:
        r.append(b); f = b + '/steamapps/libraryfolders.vdf'
        if os.path.isfile(f): r += [x.replace('\\\\', '\\') for x in re.findall(r'"path"\s+"([^"]+)"', lies(f).decode('utf-8', 'replace'))]
    r += glob.glob('/run/media/*') + glob.glob('/run/media/*/*') + glob.glob('/media/*/*')      # Speicherkarten und Laufwerke
    aus = []
    for x in r:
        x = os.path.realpath(x)
        if x not in aus and os.path.isdir(os.path.join(x, 'steamapps')): aus.append(x)
    return aus
def suchen():
    for b in bibliotheken():
        g = os.path.join(b, 'steamapps', 'common', 'Trails of Cold Steel II')
        if ist_spiel(g): return g
    return ''
def sprache(g, wert, nur=None):
    """Stellt die Sprache in der Einstellungsdatei des Spiels um (liegt im Proton-Ordner, gibt es erst nach dem ersten Start)."""
    apps = [os.path.dirname(os.path.dirname(os.path.abspath(g)))] + [b + '/steamapps' for b in bibliotheken()]; ok = False
    for a in dict.fromkeys(apps):
        for f in glob.glob(os.path.join(glob.escape(a), 'compatdata', APPID, 'pfx', 'drive_c', 'users', '*', 'AppData', 'Local', 'TrailsOfColdSteel2', 'settings.xml')):
            try:
                b = lies(f); m = re.search(rb'<Language>([^<]*)</Language>', b)
                if not m or nur and m.group(1) != nur.encode(): continue
                n = b[:m.start(1)] + wert.encode() + b[m.end(1):]
                if n != b: schreib(f, n)
                ok = True
            except OSError: pass
    return ok

# ---------- Oberflaeche ----------
def ruf(*a):
    r = subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); return r.returncode, r.stdout.decode('utf-8', 'replace').strip()
ART = next((x for x in ('kdialog', 'zenity') if shutil.which(x)), '') if os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY') else ''
# (Programm, Argument vor dem Befehl)
TERMINALS = [('x-terminal-emulator', '-e'), ('konsole', '-e'), ('gnome-terminal', '--'), ('ptyxis', '--'), ('kgx', '--'), ('xfce4-terminal', '-x'), ('mate-terminal', '-x'),
             ('kitty', ''), ('foot', ''), ('alacritty', '-e'), ('xterm', '-e')]
def terminal_oeffnen():
    """Ohne kdialog und zenity: per Doppelklick gestartet gaebe es sonst nichts zu sehen."""
    if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')): return False
    for n, o in TERMINALS:
        if shutil.which(n): subprocess.Popen([n] + ([o] if o else []) + [sys.executable, os.path.abspath(__file__), '--terminal']); return True
    return False
def zeige(t, fehler=False):
    if ART == 'kdialog': ruf('kdialog', '--title', TITEL, '--error' if fehler else '--msgbox', t)
    elif ART == 'zenity': ruf('zenity', '--error' if fehler else '--info', '--no-markup', '--width=460', '--title', TITEL, '--text', t)
    print(t)
def waehle(t, P):
    """P = [(Schluessel, Beschriftung)] -> Schluessel oder ''"""
    if ART == 'kdialog': c, r = ruf('kdialog', '--title', TITEL, '--menu', t, *[x for p in P for x in p]); return r if c == 0 else ''
    if ART == 'zenity': c, r = ruf('zenity', '--list', '--title', TITEL, '--text', t, '--width=520', '--height=300', '--hide-column=1', '--column=Nr', '--column=Aktion', *[x for p in P for x in p]); return r.split('|')[0] if c == 0 else ''
    print('\n' + t); [print('  %d) %s' % (i + 1, p[1])) for i, p in enumerate(P)]
    try: i = int(input('Nummer eingeben: ')); return P[i-1][0] if 0 < i <= len(P) else ''
    except (ValueError, EOFError): return ''
def bereiche_waehlen(an):
    """Haken setzen -> Liste der Bereiche oder None bei Abbruch"""
    t = 'Was soll deutsch sein? Alles andere bleibt englisch.'; an = list(an)
    while ART:
        if ART == 'kdialog': c, r = ruf('kdialog', '--title', TITEL, '--separate-output', '--checklist', t, *[x for k, n in BEREICHE for x in (k, n, 'on' if k in an else 'off')])
        else: c, r = ruf('zenity', '--list', '--checklist', '--title', TITEL, '--text', t, '--width=620', '--height=340', '--separator=|', '--print-column=2', '--hide-column=2', '--column=An', '--column=Nr', '--column=Bereich', *[x for k, n in BEREICHE for x in ('TRUE' if k in an else 'FALSE', k, n)])
        if c: return None
        w = [k for k in ALLE if k in re.split(r'[|\s]+', r)]
        if w: return w
        zeige('Bitte wähle mindestens einen Bereich aus.', True)
    while True:
        print('\n' + t); [print('  %d) [%s] %s' % (i + 1, 'x' if k in an else ' ', n)) for i, (k, n) in enumerate(BEREICHE)]
        try: s = input('Nummer schaltet um, Enter installiert, a bricht ab: ').strip().lower()
        except EOFError: return None
        if s == 'a': return None
        if s == '':
            if an: return [k for k in ALLE if k in an]
            print('Bitte wähle mindestens einen Bereich aus.')
        for x in re.findall(r'\d', s):
            if 0 < int(x) <= len(ALLE): an = [k for k in ALLE if (k in an) != (k == ALLE[int(x) - 1])]
def ordner_waehlen():
    if ART == 'kdialog': return ruf('kdialog', '--title', 'Ordner wählen, in dem Sen2Launcher.exe liegt', '--getexistingdirectory', os.path.expanduser('~'))[1]
    if ART == 'zenity': return ruf('zenity', '--file-selection', '--directory', '--title', 'Ordner wählen, in dem Sen2Launcher.exe liegt')[1]
    try: return input('Ordner, in dem Sen2Launcher.exe liegt: ').strip().strip('"\'')
    except EOFError: return ''
def main(a):
    if getattr(os, 'geteuid', lambda: 1)() == 0: raise Meldung('Bitte ohne sudo und nicht als root starten. Sonst gehören die Spieldateien danach root, und Steam kann sie nicht mehr ändern.')
    nur = [x[6:] for x in a if x.startswith('--nur=')]; a = [x for x in a if not x.startswith('--nur=')]
    if a and a[0] in ('--installieren', '--entfernen'):
        g = a[1] if len(a) > 1 else suchen()
        if not g: raise Meldung('Das Spiel wurde nicht gefunden. Gib den Ordner an, in dem Sen2Launcher.exe liegt.')
        print(einbauen(g, auswahl_lesen(nur[0]) if nur else ALLE) if a[0] == '--installieren' else entfernen(g)); return
    g = suchen()
    while True:
        P = []
        if g:
            da = installiert(g); P.append(('ein', 'Erneut installieren' if da else 'Installieren'))
            if da: P.append(('aus', 'Patch entfernen'))
        P += [('ordner', 'Anderen Spielordner wählen' if g else 'Spielordner wählen'), ('ende', 'Beenden')]
        w = waehle(('Spielordner:\n' + g + ('\n\nDer Patch ist installiert.' if da else '\n\nBereit zum Installieren.')) if g else 'Das Spiel wurde nicht automatisch gefunden.', P)
        if w == 'ordner':
            n = ordner_waehlen()
            if ist_spiel(n): g = n
            elif n: zeige('In diesem Ordner liegt kein Trails of Cold Steel II. Gesucht ist der Ordner, in dem Sen2Launcher.exe liegt.', True)
        elif w == 'ein':
            wahl = bereiche_waehlen(auswahl(g))
            if wahl: zeige(einbauen(g, wahl)); return
        elif w == 'aus': zeige(entfernen(g)); return
        else: return
if __name__ == '__main__':
    argv = sys.argv[1:]; warten = argv == ['--terminal']
    if warten: argv = []; ART = ''
    elif argv: ART = ''
    elif not ART and not sys.stdin.isatty() and terminal_oeffnen(): sys.exit(0)
    if warten:
        import atexit
        def ende():
            try: input('\nZum Schließen Enter drücken.')
            except (EOFError, KeyboardInterrupt): pass
        atexit.register(ende)
    try: main(argv)
    except Meldung as e: zeige(str(e), True); sys.exit(1)
    except PermissionError as e: zeige('In diesen Ordner darf nicht geschrieben werden:\n%s' % e, True); sys.exit(1)
    except Exception as e: zeige('Es ist ein Fehler aufgetreten: %s\n\nWurde schon mit dem Schreiben begonnen, starte den Patch einfach noch einmal.' % e, True); sys.exit(1)
