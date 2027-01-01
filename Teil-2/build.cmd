@echo off
rem Baut die Patch-EXE mit dem C#-Compiler, der in Windows enthalten ist (.NET Framework 4).
rem Vorher daten.bin aus dem Linux-Archiv (Ordner "daten") in diesen Ordner kopieren.
chcp 65001 >nul
cd /d "%~dp0"
if not exist daten.bin (echo daten.bin fehlt. Sie liegt im Linux-Archiv im Ordner "daten". & exit /b 1)
set "OUT=Trails of Cold Steel II – Inoffizieller Deutsch-Patch 1.6.exe"
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /optimize /platform:anycpu "/out:%OUT%" /win32icon:patch.ico /win32manifest:app.manifest /resource:daten.bin,daten.bin Patcher.cs
if errorlevel 1 exit /b 1
echo Fertig: %OUT%
