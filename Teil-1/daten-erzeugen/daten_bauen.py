"""Erzeugt daten.bin: nur Aenderungen gegenueber den Originaldateien (Verweis auf Originalstelle oder neue Bytes)."""
import os, sys, struct, hashlib, glob, zlib, pickle, multiprocessing as mp
import launcher_patch, exe_patch
G = r'G:\Launcher\Steam\steamapps\common\Trails of Cold Steel'; S = r'G:\Trails of Cold Steel Deutsch-Projekt\Steam-Sicherung'; T = r'G:\Trails of Cold Steel Deutsch-Test'
ORDNER = [r'data\scripts\ani', r'data\scripts\battle', r'data\scripts\book', r'data\scripts\scena', r'data\scripts\talk', r'data\scripts\ui', r'data\text']
K = 8; H = r'G:\Trails of Cold Steel Deutsch-Projekt\Hilfeseiten\pkg'; HB = H + '_de'
def delta(o, z):
    """Folge aus (Kopiere pos,len) und (Neu bytes)"""
    ix = {}
    for i in range(len(o) - K, -1, -1): ix.setdefault(o[i:i + K], []).append(i)
    ops = []; lit = bytearray(); p = 0; last = 0
    while p < len(z):
        best = 0; bp = 0; c = ix.get(z[p:p + K])
        if c:
            kand = c[-24:] if last not in c[-24:] else [last] + c[-23:]
            if z[p:p + K] == o[last:last + K]: kand = [last] + kand
            for q in kand:
                l = K; step = 4096
                while step:
                    while z[p + l:p + l + step] == o[q + l:q + l + step] and p + l + step <= len(z) and q + l + step <= len(o): l += step
                    step //= 2
                if l > best: best, bp = l, q
        if best:
            if lit: ops.append(bytes(lit)); lit = bytearray()
            ops.append((bp, best)); p += best; last = bp + best
        else: lit.append(z[p]); p += 1; last += 1
    if lit: ops.append(bytes(lit))
    r = b''; 
    for x in ops: r += o[x[0]:x[0] + x[1]] if isinstance(x, tuple) else x
    assert r == z; return ops
def vi(n):
    r = bytearray()
    while n > 127: r.append(n & 127 | 128); n >>= 7
    r.append(n); return bytes(r)
def fertig(z, o, n):                                                 # Hilfeseiten: Folge kommt aus Hilfeseiten\packen.py
    ops = pickle.load(open(rf'{HB if chr(92) + "D3D11_de" + chr(92) in z else H}\{os.path.basename(z)[:-3]}ops', 'rb')); assert b''.join(o[x[0]:x[0] + x[1]] if isinstance(x, tuple) else x for x in ops) == n; return ops
def eintrag(a):
    art, q, z, o, n = a; ops = [] if o == n else fertig(z, o, n) if z.endswith('.pkg') else delta(o, n); s = lambda t: vi(len(t.encode())) + t.encode()
    r = bytes([art | gruppe(art, z) << 1]) + s(q) + s(z) + hashlib.sha256(o).digest() + hashlib.sha256(n).digest() + vi(len(o)) + vi(len(n)) + vi(len(ops)); neu = b''
    for x in ops:
        if isinstance(x, tuple): r += vi(x[1] << 1 | 1) + vi(x[0])
        else: r += vi(len(x) << 1) + x; neu += x
    return r, len(neu), z, neu
def gruppe(art, z):
    """0 immer, 1 Dialoge, 2 Menues, 3 Beschreibungen, 4 Buecher, 5 Hilfeseiten. Abgewaehltes erzeugt der Patch aus dem englischen Original."""
    b = os.path.basename(z)
    if art or z.endswith('.exe'): return 0
    if '\\D3D11_de\\' in z: return 2
    if z.endswith('.pkg') or b == 't_notehelp.tbl': return 5
    if '\\book\\' in z or b == 't_book.tbl': return 4
    if '\\ui\\' in z or b.startswith('btlsys') or b in ('t_text.tbl', 't_navi.tbl', 't_fish.tbl', 't_btlsys.tbl', 't_hikitugi.tbl'): return 2
    if '\\scripts\\' in z or b in ('t_active.tbl', 't_mg02.tbl'): return 1
    assert '\\text' in z, z; return 3
def lies(p): return open(p, 'rb').read()
def aufgaben():
    A = []                                                            # Art 0: neue Datei, Art 1: ersetzte Datei (mit Sicherung)
    for d in ORDNER:
        for f in sorted(glob.glob(rf'{G}\{d}\dat_us\*')): b = os.path.basename(f); A.append((0, rf'{d}\dat_us\{b}', rf'{d}\dat_de\{b}', lies(f), lies(rf'{T}\{d}\dat_de\{b}')))
    e = lies(T + r'\ed8.exe'); A.append((0, 'ed8.exe', 'ed8de.exe', e, exe_patch.deutsch(e))); assert A[-1][4] == lies(T + r'\ed8de.exe')
    d = r'data\asset\D3D11_us'; P = sorted(glob.glob(H + r'\*.pkg')); assert len(P) == 44
    for f in P: b = os.path.basename(f); q = r'data\asset\D3D11\I_BTN0PS.pkg' if 'BTN0' in b else rf"{d}\{b.replace('HILF', 'HELP')}"; A.append((0, q, rf'{d}\{b}', lies(rf'{G}\{q}'), lies(f)))
    B = sorted(glob.glob(HB + r'\*.pkg')); assert len(B) == 53            # Menuebilder: Menuebilder\verpacken.py (Teil 1)
    for f in B: b = os.path.basename(f); A.append((0, rf'{d}\{b}', rf'data\asset\D3D11_de\{b}', lies(rf'{G}\{d}\{b}'), lies(f))); assert A[-1][4] == lies(rf'{T}\data\asset\D3D11_de\{b}'), b
    A.append((1, 'ed8.exe', 'ed8.exe', e, exe_patch.patch(e)))
    for f in (r'data\fonts\font_us.itf', r'data\fonts\font_us_hd.itf'): A.append((1, f, f, lies(rf'{S}\{f}'), lies(rf'{T}\{f}')))
    l = lies(S + r'\Sen1Launcher.exe'); A.append((1, 'Sen1Launcher.exe', 'Sen1Launcher.exe', l, launcher_patch.patch(l))); return A
if __name__ == '__main__':
    A = aufgaben(); H = os.path.dirname(os.path.abspath(__file__))
    with mp.Pool(min(8, os.cpu_count())) as P: R = P.map(eintrag, sorted(A, key=lambda a: -len(a[4])), chunksize=1)
    R.sort(key=lambda r: (r[2] == 'ed8.exe', r[2] == 'Sen1Launcher.exe', 'font' in r[2], r[2]))
    roh = b'DEP2' + struct.pack('<I', len(R)) + b''.join(r[0] for r in R); c = zlib.compressobj(9, zlib.DEFLATED, -15); d = c.compress(roh) + c.flush()
    open(H + r'\daten.bin', 'wb').write(d); os.makedirs(H + r'\pruef', exist_ok=True); open(H + r'\pruef\neue_bytes.bin', 'wb').write(b'\n@@@'.join(r[2].encode() + b'\n' + r[3] for r in R if r[3]))
    open(H + r'\pruef\Sen1Launcher.exe', 'wb').write(A[-1][4]); open(H + r'\pruef\ed8.exe', 'wb').write(next(a[4] for a in A if a[2] == 'ed8.exe'))
    print('Dateien', len(R), 'mit Aenderung', sum(r[1] > 0 for r in R), 'neue Bytes', sum(r[1] for r in R), 'gepackt', len(d))
    for r in R:
        if not r[2].startswith('data\\s') and not r[2].startswith('data\\t'): print('  ', r[2], 'neue Bytes', r[1])
