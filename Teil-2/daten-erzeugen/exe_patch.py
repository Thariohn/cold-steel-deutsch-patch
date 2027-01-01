"""ed8_2_PC_US.exe: gibt bei Language=German an ed8_2_PC_DE.exe weiter, genau wie das Original bei Japanese an ed8_2_PC_JP.exe."""
import struct
P = struct.pack
def patch(o):
    b = bytearray(o); off = lambda va: va - 0x401000 + 0x400                          # nur .text, feste Ladeadresse
    JA, JP, FLAG, HOEHLE, ENDE = 0x90B868, 0x90B87C, 0x1179F00, 0x8E92C0, 0x8E9400    # FLAG: freier, genullter Rest der letzten .data-Seite
    pe = struct.unpack_from('<I', b, 60)[0]; h = pe + 24 + struct.unpack_from('<H', b, pe + 20)[0]
    assert struct.unpack_from('<I', b, pe + 52)[0] == 0x400000 and not struct.unpack_from('<H', b, pe + 94)[0] & 0x40
    assert b[h:h + 24] == b'.text\0\0\0' + P('<4I', 0x4E82BA, 0x1000, 0x4E8400, 0x400) and not any(b[off(HOEHLE) - 6:off(ENDE)])
    d = struct.unpack_from('<2I', b, h + 88); assert b[h + 80:h + 85] == b'.data' and 0x400000 + d[1] + d[0] <= FLAG < 0x400000 + (d[1] + d[0] + 0xFFF & ~0xFFF)
    A, B = off(0x6D024D), off(0x6D0288); ro = lambda va: va - 0x8EA000 + 0x4E8800
    assert b[A:A + 15] == b'\x50\x68' + P('<I', JA) + b'\xff\xd3\x83\xc4\x08\x85\xc0\x75\x7d' and b[B:B + 5] == b'\x68' + P('<I', JP)
    assert b[ro(JA):ro(JA) + 9] == b'Japanese\0' and b[ro(JP):ro(JP) + 7] == b'JP.exe\0'
    ger, de = HOEHLE, HOEHLE + 7; c = bytearray(b'German\0DE.exe\0'); s1 = HOEHLE + len(c)
    rel = lambda ziel, laenge: P('<i', ziel - (HOEHLE + len(c) + laenge))
    def vgl(t): c.extend(b'\x50\x68' + P('<I', t) + b'\xff\xd3\x83\xc4\x08\x85\xc0')   # push eax; push Text; call ebx (strcmp)
    c += b'\x50'; vgl(JA); c += b'\x59\x0f\x84' + rel(0x6D025C, 6 + 1)                 # Sprache merken; Japanese: weiter wie im Original
    c += b'\x8b\xc1'; vgl(ger); c += b'\x0f\x85' + rel(0x6D02D9, 6)                    # weder noch: weiter ohne Weitergabe
    c += b'\xc6\x05' + P('<I', FLAG) + b'\x01'; c += b'\xe9' + rel(0x6D025C, 5); s2 = HOEHLE + len(c)
    c += b'\x80\x3d' + P('<I', FLAG) + b'\x01\x74\x0a\x68' + P('<I', JP); c += b'\xe9' + rel(0x6D028D, 5)
    c += b'\x68' + P('<I', de); c += b'\xe9' + rel(0x6D028D, 5)
    assert HOEHLE + len(c) <= ENDE
    b[off(HOEHLE):off(HOEHLE) + len(c)] = c
    b[A:A + 6] = b'\xe9' + P('<i', s1 - 0x6D0252) + b'\x90'; b[B:B + 5] = b'\xe9' + P('<i', s2 - 0x6D028D)
    b[h + 8:h + 12] = P('<I', 0x4E8400); return bytes(b)                               # Abschnitt bis zum Rohende
def deutsch(o):
    """ed8_2_PC_US.exe -> ed8_2_PC_DE.exe: deutsche Skripte, Texte und Zusatzinhalte aus dat_de, deutsche Hilfeseiten (I_NOTE_HILF) und deutsches Sammelpaket"""
    assert o.count(b'dat_us') == 24 and b'dat_de' not in o; assert o.count(b'%s Autosave\0') == 1 and o.count(b'I_NOTE_HELP') == 2 and o.count(b'I_DURANTE\0') == 1
    return bilder(bytearray(o.replace(b'dat_us', b'dat_de').replace(b'I_NOTE_HELP', b'I_NOTE_HILF').replace(b'I_DURANTE\0', b'I_HILF_DE\0').replace(b'%s Autosave\0', b'Autosave %s\0')))
def bilder(b):
    """Bildpakete zuerst in data/asset/D3D11_de suchen, dann wie im Original in D3D11_us und D3D11. Stelle 17 des Pfads ist nur nach dem ersten Fehlversuch ein 'd'."""
    off = lambda va: va - 0x401000 + 0x400; US, OHNE, HOEHLE, ENDE = 0x8EBD3C, 0x8EBD58, 0x8E92C0, 0x8E9400; ro = lambda va: va - 0x8EA000 + 0x4E8800
    assert b[ro(US):ro(US) + 27] == b'data/asset/D3D11_us/%s.pkg\0' and b[ro(OHNE):ro(OHNE) + 24] == b'data/asset/D3D11/%s.pkg\0' and not any(b[off(HOEHLE) - 6:off(ENDE)])
    c = bytearray(b'data/asset/D3D11_de/%s.pkg\0'); start, rueck = 0x403AF8, 0x403B2F
    assert b[off(start):off(start) + 5] == b'\x68' + P('<I', US) and b[off(rueck):off(rueck) + 5] == b'\x68' + P('<I', OHNE)
    b[off(start) + 1:off(start) + 5] = P('<I', HOEHLE); b[off(rueck):off(rueck) + 5] = b'\xe9' + P('<i', HOEHLE + len(c) - rueck - 5); c += b'\x80\x7f\x11\x64\x75\x0a'
    for text, ziel in ((US, start + 5), (OHNE, rueck + 5)): c += b'\x68' + P('<I', text); c += b'\xe9' + P('<i', ziel - (HOEHLE + len(c) + 5))
    b[off(HOEHLE):off(HOEHLE) + len(c)] = c; pe = struct.unpack_from('<I', b, 60)[0]; h = pe + 24 + struct.unpack_from('<H', b, pe + 20)[0]
    assert b[h:h + 12] == b'.text\0\0\0' + P('<I', 0x4E82BA); b[h + 8:h + 12] = P('<I', 0x4E8400); return bytes(b)
