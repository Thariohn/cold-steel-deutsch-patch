# Trails of Cold Steel – Inoffizieller Deutsch-Patch (German Translation)

Kostenloser Fan-Patch, der die Steam-Versionen von "The Legend of Heroes: Trails of Cold Steel" ins Deutsche übersetzt: Dialoge, Menüs, Beschreibungen, Bücher und Hilfeseiten. Für Windows, Steam Deck und Linux.

*Unofficial German translation patch for the Steam versions of Trails of Cold Steel. [English summary below](#english).*

## Download

| Spiel | Version | Download | Anleitung | Quellcode |
|---|---|---|---|---|
| Trails of Cold Steel | 1.10 (Beta) | [Download](../../releases/tag/teil1-v1.10) | [Steam-Guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3863271059) | [Teil-1](Teil-1) |
| Trails of Cold Steel II | 1.6 (Beta) | [Download](../../releases/tag/teil2-v1.6) | [Steam-Guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3865371521) | [Teil-2](Teil-2) |

Die weiteren Teile folgen.

Lade beim Download die Datei mit "Windows" oder "Linux-Steam-Deck" im Namen herunter. "Source code (zip)" und "Source code (tar.gz)" legt GitHub automatisch dazu, das ist nicht der Patch.

Installieren, Entfernen, Bilder und Prüfsummen stehen im jeweiligen Steam-Guide.

## Bilder

<details open>
<summary><b>Trails of Cold Steel II</b></summary>

<table>
<tr>
<td width="50%"><img src="Teil-2/bilder/titelmenue.jpg" alt="Trails of Cold Steel II: Titelmenü"><br>Titelmenü</td>
<td width="50%"><img src="Teil-2/bilder/dialog.jpg" alt="Trails of Cold Steel II: Dialog"><br>Dialog</td>
</tr>
<tr>
<td width="50%"><img src="Teil-2/bilder/hilfeseite.jpg" alt="Trails of Cold Steel II: Hilfeseite"><br>Hilfeseite</td>
<td width="50%"><img src="Teil-2/bilder/untertitel.jpg" alt="Trails of Cold Steel II: Untertitel in der Rückblende"><br>Untertitel in der Rückblende</td>
</tr>
</table>

</details>

<details>
<summary><b>Trails of Cold Steel</b></summary>

<table>
<tr>
<td width="50%"><img src="Teil-1/bilder/titelmenue.jpg" alt="Trails of Cold Steel: Titelmenü"><br>Titelmenü</td>
<td width="50%"><img src="Teil-1/bilder/dialog.jpg" alt="Trails of Cold Steel: Dialog"><br>Dialog</td>
</tr>
<tr>
<td width="50%"><img src="Teil-1/bilder/menue.jpg" alt="Trails of Cold Steel: Menü"><br>Menü</td>
<td width="50%"><img src="Teil-1/bilder/notizbuch.jpg" alt="Trails of Cold Steel: Quests im Notizbuch"><br>Quests im Notizbuch</td>
</tr>
</table>

</details>

## Gut zu wissen

- **Ein Fan-Projekt von Throndor, umgesetzt mit KI.** Von mir kommen die Idee, die Regeln für die Übersetzung, die Entscheidung, was englisch bleibt, und die Tests im Spiel unter Windows und auf dem Steam Deck. Den Text und den Code hat eine KI nach diesen Vorgaben geschrieben.
- Die Übersetzung wurde danach einmal komplett mit KI gegen das englische Original gelesen und korrigiert. Komplett durchgespielt ist sie noch nicht, deshalb sind die Patches eine Beta.
- **Fehler gefunden?** Melde ihn hier auf GitHub unter [Issues](../../issues) oder in den Kommentaren im Steam-Guide. Am besten mit Teil, Version und der Stelle im Spiel, gern auch mit Bild.
- Namen, Orte, Gegenstände und Quest-Titel bleiben absichtlich englisch.
- Die EXE ist nicht signiert. Windows kann deshalb beim Start warnen, und einzelne Virenscanner können sie vorsorglich melden.

## So arbeitet der Patch

1. Er findet den Spielordner über Steam, oder du wählst ihn selbst aus.
2. Er prüft die SHA-256-Summe jeder Originaldatei. Passt eine nicht, bricht er ab und ändert nichts.
3. Er erzeugt die deutschen Dateien auf deinem PC aus deinen eigenen Spieldateien und den mitgelieferten Änderungen.
4. Von jeder Originaldatei, die er ändert, legt er vorher eine Kopie im Ordner "Deutsch-Patch-Sicherung" an.
5. Er stellt die Sprache in der Einstellungsdatei des Spiels auf Deutsch.
6. "Patch entfernen" spielt die Originale zurück und löscht die neuen Dateien.

Der Patch enthält keine Spiel-EXE und keinen Launcher. Am Spielprogramm und am Launcher ändert er nur wenige Bytes, damit "German" als Sprache auswählbar ist. Er nutzt kein Internet, braucht keine Administratorrechte und schreibt nichts in die Registry.

## Quellcode

| Datei | Zweck |
|---|---|
| `Patcher.cs` | kompletter Quellcode der Windows-EXE |
| `build.cmd` | baut die EXE |
| `app.manifest`, `patch.ico` | Manifest (keine Administratorrechte) und Symbol |
| `linux/` | die Skripte aus dem Linux-Archiv. `start.sh` heißt dort `Inoffizieller Deutsch-Patch.sh` |
| `daten-erzeugen/` | die Skripte, mit denen die Änderungsdaten (`daten.bin`) entstanden sind. Nur zum Nachlesen: Sie brauchen das Originalspiel und weitere Arbeitsdateien |

### Die EXE selbst bauen

1. Lade das Linux-Archiv der passenden Version herunter und kopiere `daten/daten.bin` neben `Patcher.cs`. Dieselbe Datei steckt in der EXE.
2. Starte `build.cmd`. Benutzt wird der C#-Compiler, der in Windows schon enthalten ist.

Die Prüfsumme ist danach nicht dieselbe, weil der Compiler jedes Mal eine neue Bauzeit und eine neue Kennung einträgt. Das sind höchstens 20 Bytes, alles andere stimmt mit der veröffentlichten EXE überein, wenn dieselbe Compiler-Version benutzt wird.

### Aufbau von daten.bin

Rohdaten im Deflate-Format. Entpackt beginnen sie mit `DEP2` und der Zahl der Dateien. Zu jeder Datei stehen dort Quelle, Ziel, beide SHA-256-Summen und eine Liste von Schritten: "übernimm diese Stelle aus dem Original" oder "füge diese neuen Bytes ein". Gelesen wird das in `Patcher.cs` in `Laden()` und `Bauen()`.

## English

This is a free, unofficial German fan translation for the Steam versions of "The Legend of Heroes: Trails of Cold Steel". It runs on Windows, Steam Deck and Linux. The installer and the guides are in German.

- **A fan project by Throndor, made with the help of AI.** The idea, the translation rules, the decision what stays in English and the in-game testing on Windows and Steam Deck are mine. The text and the code were written by AI following these rules. The translation was then checked once against the English original, also with AI. It has not been played through completely, so the patches are a beta.
- Found a mistake? Please report it under [Issues](../../issues) or in the comments of the Steam guide.
- You need your own copy of the game. The patch contains no complete game files. It checks your original files with SHA-256, creates the German files on your PC and backs up every original file it changes.
- It does not use the internet, does not need administrator rights and can be removed completely.
- `Patcher.cs` is the complete source code of the Windows EXE. To build it, copy `daten/daten.bin` from the Linux archive of the same version next to `Patcher.cs` and run `build.cmd`. It uses the C# compiler that is part of Windows. With the same compiler version, the result differs from the released EXE in no more than 20 bytes (build time and module ID).
- `linux/` contains the scripts from the Linux archive. `daten-erzeugen/` contains the scripts that created the patch data. They are for reference only, because they need the original game and other working files.

This is a fan project with no connection to Nihon Falcom or the publishers of the games. All rights to the games belong to their respective owners. Use at your own risk.

## Rechtliches

Dies ist ein inoffizielles Fan-Projekt ohne Verbindung zu Nihon Falcom oder den Publishern der Spiele. Alle Rechte an den Spielen liegen bei den jeweiligen Inhabern. Nutzung auf eigene Gefahr. Bitte lade weder Originaldateien noch einen fertig gepatchten Spielordner hoch.
