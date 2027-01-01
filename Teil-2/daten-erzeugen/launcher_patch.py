"""Ergaenzt "German" im Launcher, ohne ihn neu zu kompilieren: neuer Abschnitt am Dateiende, Rest bleibt gleich."""
import struct
U = struct.unpack_from; P = struct.pack
def patch(o):
    b = bytearray(o); pe = U('<I', b, 60)[0]; ende = pe + 24 + U('<H', b, pe + 20)[0] + 40 * U('<H', b, pe + 6)[0]
    assert pe == 0x80; kopf = b[pe:ende]; b[0x40:ende] = kopf + bytes(pe - 0x40); b[60:64] = P('<I', 0x40)      # Platz statt DOS-Hinweistext
    pe = U('<I', b, 60)[0]; n = U('<H', b, pe + 6)[0]; opt = pe + 24; st = opt + U('<H', b, pe + 20)[0]
    S = [U('<4I', b, st + 40 * i + 8) for i in range(n)]
    off = lambda rva: next(rva - v + r for vs, v, rs, r in S if v <= rva < v + rs)
    cli = off(U('<I', b, opt + 96 + 14 * 8)[0]); mrva, msize = U('<2I', b, cli + 8); m = off(mrva); md = bytearray(b[m:m + msize])
    k = 16 + U('<I', md, 12)[0]; ns = U('<H', md, k + 2)[0]; k += 4; str_ = {}
    for _ in range(ns):
        e = md.index(0, k + 8); str_[bytes(md[k + 8:e]).decode()] = k; k = (e + 4) & ~3
    us_h = str_['#US']; uo, ul = U('<2I', md, us_h); us = bytearray(md[uo:uo + ul]); tb, tl = U('<2I', md, str_['#~'])
    def neu(s):
        d = s.encode('utf-16le') + b'\0'; t = 0x70000000 | len(us); us.extend(bytes([len(d)]) + d); return P('<I', t)
    def text(tok):
        i = tok & 0xffffff; l = us[i]; i += 1
        if l & 0x80: l = (l & 0x3f) << 8 | us[i]; i += 1
        return bytes(us[i:i + l - 1]).decode('utf-16le')
    while len(us) > 1 and us[-1] == 0 and us[-2] == 0: us.pop()
    ger = neu('German')
    # Konstruktor: hinter Add("Japanese") der ersten Sprachliste ein drittes Add("German")
    CT = 0x5188; c = off(CT); fl, ms, size, sig = U('<HHII', b, c); il = bytes(b[c + 12:c + 12 + size])
    assert text(U('<I', il, 0x3c3)[0]) == 'Language' and text(U('<I', il, 0x3d9)[0]) == 'Japanese' and il[0x3dd] == 0x6f and not fl & 8
    il = il[:0x3e2] + b'\x25\x72' + ger + il[0x3dd:0x3e2] + il[0x3e2:]
    # Vorauswahl ohne Einstellungsdatei: dritter Eintrag (German) statt erster
    assert il[0x41c:0x41c + 2] == b'\x16\x6f'; il = il[:0x41c] + b'\x18' + il[0x41c + 1:]; ctor = P('<HHII', fl, ms, len(il), sig) + il
    # LaunchGame bleibt: der Launcher startet ed8_2_PC_US.exe, und die gibt bei "German" selbst weiter (exe_patch.py)
    va = max((v + max(vs, rs) + 0x1fff) & ~0x1fff for vs, v, rs, r in S); sec = bytearray(ctor)
    sec += bytes(-len(sec) % 4); nm = va + len(sec)
    while len(us) % 4: us.append(0)
    while len(md) % 4: md.append(0)
    for alt_, neu_ in ((CT, va),):
        q = P('<I', alt_); z = [i for i in range(tb, tb + tl - 3) if md[i:i + 4] == q]; assert len(z) == 1, z; md[z[0]:z[0] + 4] = P('<I', neu_)
    md[us_h:us_h + 8] = P('<2I', len(md), len(us)); md += us; sec += md
    raw = len(b); assert raw % 512 == 0; vs = len(sec); sec += bytes(-len(sec) % 512); h = st + 40 * n; assert h + 40 <= U('<I', b, opt + 60)[0] and not any(b[h:h + 40])
    b[h:h + 40] = b'.deutsch' + P('<4I', vs, va, len(sec), raw) + bytes(12) + P('<I', 0x60000060)
    b[pe + 6:pe + 8] = P('<H', n + 1); b[opt + 56:opt + 60] = P('<I', (va + vs + 0x1fff) & ~0x1fff); b[cli + 8:cli + 16] = P('<2I', nm, len(md)); b[opt + 64:opt + 68] = bytes(4)
    return bytes(b + sec)
