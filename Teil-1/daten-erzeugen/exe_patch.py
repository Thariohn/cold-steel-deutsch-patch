"""ed8.exe: gibt bei Language=German an ed8de.exe weiter, genau wie das Original bei Japanese an ed8jp.exe."""
import struct
P = struct.pack; BASIS = 0x400000
def patch(o):
    b = bytearray(o); off = lambda va: va - 0x401000 + 0x400                          # nur .text, feste Ladeadresse
    JA, JP, STRCMP, FLAG, HOEHLE = 0xB62DAC, 0xB62D98, 0x136A190, 0x1368F00, 0xB37980   # FLAG: freier Rest der letzten .data-Seite
    ENDE = off(0xB37A00); assert not any(b[off(HOEHLE) - 8:ENDE])
    A, B = off(0x7BF59D), off(0x7BF603)
    assert b[A:A + 6] == b'\x53\x68' + P('<I', JA) and b[A + 6:A + 12] == b'\xff\x15' + P('<I', STRCMP) and b[B:B + 5] == b'\x68' + P('<I', JP)
    ro = lambda va: va - 0xB38000 + 0x736E00
    assert b[ro(JA):ro(JA) + 9] == b'Japanese\0' and b[ro(JP):ro(JP) + 10] == b'ed8jp.exe\0'
    ger, de = HOEHLE, HOEHLE + 7; c = bytearray(b'German\0ed8de.exe\0'); s1 = HOEHLE + len(c)
    rel = lambda ziel, laenge: P('<i', ziel - (HOEHLE + len(c) + laenge))
    def vgl(t): c.extend(b'\x53\x68' + P('<I', t) + b'\xff\x15' + P('<I', STRCMP) + b'\x83\xc4\x08\x85\xc0')
    vgl(JA); c += b'\x0f\x84' + rel(0x7BF5B4, 6)                                       # Japanese: weiter wie im Original
    vgl(ger); c += b'\x0f\x85' + rel(0x7BF655, 6)                                      # weder noch: weiter ohne Weitergabe
    c += b'\xc6\x05' + P('<I', FLAG) + b'\x01'; c += b'\xe9' + rel(0x7BF5B4, 5); s2 = HOEHLE + len(c)
    c += b'\x80\x3d' + P('<I', FLAG) + b'\x01\x74\x0a\x68' + P('<I', JP); c += b'\xe9' + rel(0x7BF608, 5)
    c += b'\x68' + P('<I', de); c += b'\xe9' + rel(0x7BF608, 5)
    assert off(HOEHLE) + len(c) <= ENDE
    b[off(HOEHLE):off(HOEHLE) + len(c)] = c
    b[A:A + 6] = b'\xe9' + P('<i', s1 - 0x7BF5A2) + b'\x90'; b[B:B + 5] = b'\xe9' + P('<i', s2 - 0x7BF608)
    pe = struct.unpack_from('<I', b, 60)[0]; h = pe + 24 + struct.unpack_from('<H', b, pe + 20)[0]
    assert b[h:h + 12] == b'.text\0\0\0' + P('<I', 0x736978); b[h + 8:h + 12] = P('<I', 0x736A00)                   # Abschnitt bis zum Rohende
    return bytes(b)
def deutsch(o):
    """ed8.exe -> ed8de.exe: deutsche Skripte/Texte, deutsche Hilfeseiten, deutsches Sammelpaket (Steuerungsseite fuer Xbox und Tastatur)"""
    b = bytearray(o.replace(b'dat_us', b'dat_de').replace(b'I_NOTE_HELP', b'I_NOTE_HILF'))
    assert b.count(b'%s Autosave\0') == 1; b = b.replace(b'%s Autosave\0', b'Autosave %s\0')
    P = 0x745fcc; assert b[P:P + 9] == b'I_BTN0PS\0'; b[P:P + 8] = b'I_BTN0DE'; return bilder(b)   # nur der Paketname, nicht der Bildname bei 0x73b44c
def bilder(b):
    """Bildpakete zuerst in data/asset/D3D11_de suchen, dann wie im Original in D3D11_us und D3D11. Stelle 17 des Pfads ist nur nach dem ersten Fehlversuch ein 'd'."""
    P = struct.pack; off = lambda va: va - 0x401000 + 0x400; US, OHNE, HOEHLE, ENDE = 0xB39F54, 0xB39F70, 0xB37980, 0xB37A00; ro = lambda va: va - 0xB38000 + 0x736E00
    assert b[ro(US):ro(US) + 27] == b'data/asset/D3D11_us/%s.pkg\0' and b[ro(OHNE):ro(OHNE) + 24] == b'data/asset/D3D11/%s.pkg\0' and not any(b[off(HOEHLE) - 8:off(ENDE)])
    c = bytearray(b'data/asset/D3D11_de/%s.pkg\0')
    for start, rueck, vergleich in ((0x425BCF, 0x425C08, b'\x80\x7f\x11\x64'), (0x425C5B, 0x425C9B, b'\x80\xbd\x0d\xff\xff\xff\x64')):
        assert b[off(start):off(start) + 5] == b'\x68' + P('<I', US) and b[off(rueck):off(rueck) + 5] == b'\x68' + P('<I', OHNE)
        b[off(start) + 1:off(start) + 5] = P('<I', HOEHLE); b[off(rueck):off(rueck) + 5] = b'\xe9' + P('<i', HOEHLE + len(c) - rueck - 5); c += vergleich + b'\x75\x0a'
        for text, ziel in ((US, start + 5), (OHNE, rueck + 5)): c += b'\x68' + P('<I', text); c += b'\xe9' + P('<i', ziel - (HOEHLE + len(c) + 5))
    assert HOEHLE + len(c) <= ENDE; b[off(HOEHLE):off(HOEHLE) + len(c)] = c
    pe = struct.unpack_from('<I', b, 60)[0]; h = pe + 24 + struct.unpack_from('<H', b, pe + 20)[0]; assert b[h:h + 12] == b'.text\0\0\0' + P('<I', 0x736978); b[h + 8:h + 12] = P('<I', 0x736A00); return bytes(b)
