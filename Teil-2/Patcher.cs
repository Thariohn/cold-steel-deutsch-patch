using System; using System.Collections.Generic; using System.Diagnostics; using System.Drawing; using System.IO; using System.IO.Compression; using System.Linq;
using System.Reflection; using System.Security.Cryptography; using System.Text; using System.Text.RegularExpressions; using System.Threading; using System.Windows.Forms; using Microsoft.Win32;
[assembly: AssemblyTitle("Trails of Cold Steel II – Inoffizieller Deutsch-Patch")] [assembly: AssemblyProduct("Inoffizieller deutscher Fan-Patch")] [assembly: AssemblyVersion("1.6.0.0")] [assembly: AssemblyFileVersion("1.6.0.0")]

class Meldung : Exception { public Meldung(string s) : base(s) { } }

class Eintrag { public bool Ersetzt; public int Gruppe; public string Quelle, Ziel, HashQuelle, HashZiel; public int LenZiel; public List<int[]> Ops = new List<int[]>(); }

static class Patch {
    public const string Spiel = @"bin\Win32\ed8_2_PC_US.exe"; public const string Sicherung = "Deutsch-Patch-Sicherung"; const string Liste = "installiert.txt";
    static byte[] D; static int P; static List<Eintrag> E;
    static int Zahl() { int r = 0, s = 0; while (true) { byte b = D[P++]; r |= (b & 127) << s; if (b < 128) return r; s += 7; } }
    static string Text() { int n = Zahl(); string s = Encoding.UTF8.GetString(D, P, n); P += n; return s; }
    static string Hex(byte[] b, int o) { return BitConverter.ToString(b, o, 32).Replace("-", ""); }
    public static string Hash(byte[] b) { using (var h = SHA256.Create()) return Hex(h.ComputeHash(b), 0); }
    static void Laden() {
        if (E != null) return;
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("daten.bin")) using (var z = new DeflateStream(s, CompressionMode.Decompress)) using (var m = new MemoryStream()) { z.CopyTo(m); D = m.ToArray(); }
        if (Encoding.ASCII.GetString(D, 0, 4) != "DEP2") throw new Meldung("Die Patch-Datei ist beschädigt. Bitte neu herunterladen.");
        int n = BitConverter.ToInt32(D, 4); P = 8; var l = new List<Eintrag>();
        for (int i = 0; i < n; i++) {
            var e = new Eintrag(); int art = D[P++]; e.Ersetzt = (art & 1) == 1; e.Gruppe = art >> 1; e.Quelle = Text(); e.Ziel = Text(); e.HashQuelle = Hex(D, P); P += 32; e.HashZiel = Hex(D, P); P += 32; Zahl(); e.LenZiel = Zahl();
            int k = Zahl(); while (k-- > 0) { int x = Zahl(); if ((x & 1) == 1) e.Ops.Add(new[] { 1, Zahl(), x >> 1 }); else { e.Ops.Add(new[] { 0, P, x >> 1 }); P += x >> 1; } }
            l.Add(e);
        }
        E = l;
    }
    // Was übersetzt werden soll. Die Reihenfolge entspricht der Gruppennummer in den Änderungsdaten (1 bis 5), die Namen stehen in installiert.txt.
    public static readonly string[] Namen = { "dialoge", "menues", "beschreibungen", "buecher", "hilfe" };
    public static readonly string[] Texte = { "Dialoge, Auswahlmöglichkeiten und Untertitel", "Menüs, Meldungen und Einblendungen", "Beschreibungen (Gegenstände, Arts, Quests, Monster, Figuren)", "Bücher im Notizbuch", "Hilfeseiten" };
    const string Kennung = "auswahl=";
    public static bool[] Lies(string s) {
        var t = s.Split(new[] { ',', ';' }, StringSplitOptions.RemoveEmptyEntries).Select(x => x.Trim().ToLowerInvariant()).ToArray();
        if (t.Length == 0 || t.Any(x => !Namen.Contains(x))) throw new Meldung("Unbekannte Auswahl. Möglich sind: " + string.Join(",", Namen)); return Namen.Select(x => t.Contains(x)).ToArray();
    }
    // Auswahl beim letzten Einbau. Ältere Versionen des Patches haben immer alles übersetzt.
    public static bool[] Auswahl(string g) {
        try { string f = Path.Combine(g, Sicherung, Liste); if (File.Exists(f)) foreach (var z in File.ReadAllLines(f)) if (z.StartsWith(Kennung)) return Lies(z.Substring(Kennung.Length)); } catch { }
        return Namen.Select(x => true).ToArray();
    }
    static readonly byte[] HELP = Encoding.ASCII.GetBytes("I_NOTE_HELP");
    // Abgewählte Datei: das englische Original. Nur der Name der Hilfebilder wird angepasst, weil die deutsche EXE sie unter I_NOTE_HILF sucht.
    static byte[] Englisch(Eintrag e, byte[] q) {
        if (e.Ziel.Contains(@"\D3D11_de\")) return q; var r = (byte[])q.Clone();
        for (int i = Array.IndexOf(r, HELP[0]); i >= 0 && i + HELP.Length <= r.Length; i = Array.IndexOf(r, HELP[0], i + 1)) {
            int k = 1; while (k < HELP.Length && r[i + k] == HELP[k]) k++; if (k == HELP.Length) { r[i + 8] = (byte)'I'; r[i + 9] = (byte)'L'; r[i + 10] = (byte)'F'; }
        }
        return r;
    }
    static byte[] Bauen(Eintrag e, byte[] q) {
        if (e.HashQuelle == e.HashZiel) return q;
        var r = new byte[e.LenZiel]; int p = 0;
        foreach (var o in e.Ops) { Buffer.BlockCopy(o[0] == 1 ? q : D, o[1], r, p, o[2]); p += o[2]; }
        if (p != r.Length || Hash(r) != e.HashZiel) throw new Meldung("Interner Fehler beim Erzeugen von " + e.Ziel + ". Es wurde nichts verändert."); return r;
    }
    static Dictionary<string, string> Stand(string g) {
        var d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase); string f = Path.Combine(g, Sicherung, Liste);
        if (File.Exists(f)) foreach (var z in File.ReadAllLines(f)) { var t = z.Split('|'); if (t.Length == 2 && !t[1].Contains("..") && !Path.IsPathRooted(t[1])) d[t[1]] = t[0]; }
        return d;
    }
    public static bool Installiert(string g) { return File.Exists(Path.Combine(g, Sicherung, Liste)); }
    static void Pruefen(string g) {
        if (!Directory.Exists(g) || !File.Exists(Path.Combine(g, Spiel)) || !Directory.Exists(Path.Combine(g, @"data\text\dat_us")))
            throw new Meldung("In diesem Ordner liegt kein Trails of Cold Steel II. Gesucht ist der Ordner, in dem Sen2Launcher.exe liegt.");
        string voll = Path.GetFullPath(g).TrimEnd('\\') + "\\";
        foreach (var n in new[] { "ed8_2_PC_US", "ed8_2_PC_DE", "ed8_2_PC_JP", "Sen2Launcher" }) foreach (var p in Process.GetProcessesByName(n)) {
            bool hier; try { hier = p.MainModule.FileName.StartsWith(voll, StringComparison.OrdinalIgnoreCase); } catch { hier = true; }
            if (hier) throw new Meldung("Bitte zuerst das Spiel und den Launcher schließen.");
        }
    }
    static void Schreiben(string f, byte[] b) {
        Directory.CreateDirectory(Path.GetDirectoryName(f)); string t = f + ".neu"; File.WriteAllBytes(t, b);
        if (File.Exists(f)) { File.SetAttributes(f, FileAttributes.Normal); File.Delete(f); } File.Move(t, f);
    }
    public static string Installieren(string g, Action<int> fort, bool[] wahl) {
        if (!wahl.Any(x => x)) throw new Meldung("Bitte wähle mindestens einen Bereich aus."); Pruefen(g); Laden(); var st = Stand(g); var neu = new List<KeyValuePair<Eintrag, byte[]>>(); var orig = new Dictionary<string, byte[]>(); int i = 0;
        // Zuerst alles im Speicher erzeugen und prüfen. Geschrieben wird erst, wenn jede Datei stimmt.
        foreach (var e in E) {
            string f = Path.Combine(g, e.Quelle); if (!File.Exists(f)) throw new Meldung("Es fehlt eine Spieldatei: " + e.Quelle + "\nBitte lass Steam oder GOG die Spieldateien prüfen. Es wurde nichts verändert.");
            byte[] b = File.ReadAllBytes(f); string h = Hash(b);
            if (h != e.HashQuelle) {
                string s = Path.Combine(g, Sicherung, e.Quelle), alt;
                if (st.TryGetValue(e.Quelle, out alt) && alt == h && File.Exists(s)) { b = File.ReadAllBytes(s); h = Hash(b); }
            }
            if (h != e.HashQuelle) throw new Meldung("Diese Datei ist nicht das Original der Steam-Version: " + e.Quelle + "\nMöglicherweise ist schon ein anderer Patch oder Mod installiert. Lass Steam oder GOG die Spieldateien prüfen und versuche es dann noch einmal. Es wurde nichts verändert.");
            if (e.Ersetzt) orig[e.Ziel] = b;
            neu.Add(new KeyValuePair<Eintrag, byte[]>(e, e.Gruppe == 0 || wahl[e.Gruppe - 1] ? Bauen(e, b) : Englisch(e, b))); fort(++i * 60 / E.Count);
        }
        string si = Path.Combine(g, Sicherung); Directory.CreateDirectory(si);
        foreach (var o in orig) Schreiben(Path.Combine(si, o.Key), o.Value);
        foreach (var x in neu) st[x.Key.Ziel] = x.Key.Gruppe == 0 || wahl[x.Key.Gruppe - 1] ? x.Key.HashZiel : Hash(x.Value);
        Schreiben(Path.Combine(si, Liste), Encoding.UTF8.GetBytes(Kennung + string.Join(";", Namen.Where((x, j) => wahl[j]).ToArray()) + "\r\n" + string.Join("\r\n", st.Select(x => x.Value + "|" + x.Key).ToArray())));
        i = 0; foreach (var x in neu) { Schreiben(Path.Combine(g, x.Key.Ziel), x.Value); fort(60 + ++i * 40 / neu.Count); }
        string rest = wahl.All(x => x) ? "" : "\n\nEnglisch bleibt wie gewünscht:\n" + string.Join("\n", Texte.Where((x, j) => !wahl[j]).ToArray());
        return (Sprache("German", null) ? "Fertig! Die Sprache steht jetzt auf Deutsch. Starte das Spiel wie gewohnt." : "Fertig! Starte das Spiel. Im Launcher muss unter \"Language\" der Eintrag \"German\" stehen. Ist dort etwas anderes gewählt, stelle es um.") + rest;
    }
    public static string Entfernen(string g, Action<int> fort) {
        Pruefen(g); if (!Installiert(g)) throw new Meldung("Der inoffizielle Deutsch-Patch ist in diesem Ordner nicht installiert.");
        var st = Stand(g); var rest = new List<string>(); string si = Path.Combine(g, Sicherung); int i = 0;
        foreach (var x in st) if (File.Exists(Path.Combine(si, x.Key)) == false && File.Exists(Path.Combine(g, x.Key)) && !Neu(x.Key)) throw new Meldung("Die Sicherung ist unvollständig: " + x.Key + "\nLass Steam oder GOG die Spieldateien prüfen. Es wurde nichts verändert.");
        foreach (var x in st) {
            string f = Path.Combine(g, x.Key), s = Path.Combine(si, x.Key); fort(++i * 100 / st.Count);
            if (!File.Exists(f)) { if (File.Exists(s)) Schreiben(f, File.ReadAllBytes(s)); continue; }
            if (Hash(File.ReadAllBytes(f)) != x.Value) { if (!File.Exists(s) || Hash(File.ReadAllBytes(f)) != Hash(File.ReadAllBytes(s))) rest.Add(x.Key); continue; }   // inzwischen von Steam oder von Hand geändert
            if (File.Exists(s)) Schreiben(f, File.ReadAllBytes(s)); else File.Delete(f);
        }
        foreach (var d in st.Keys.Select(k => Path.GetDirectoryName(Path.Combine(g, k))).Distinct()) if ((d.EndsWith("dat_de") || d.EndsWith("D3D11_de")) && Directory.Exists(d) && !Directory.EnumerateFileSystemEntries(d).Any()) Directory.Delete(d);
        foreach (var k in st.Keys) if (File.Exists(Path.Combine(si, k))) File.Delete(Path.Combine(si, k));
        File.Delete(Path.Combine(si, Liste)); foreach (var d in new[] { @"data\fonts", "data", @"bin\Win32", "bin", "" }) { string o = Path.Combine(si, d); if (Directory.Exists(o) && !Directory.EnumerateFileSystemEntries(o).Any()) Directory.Delete(o); }
        Sprache("English", "German");
        return "Der inoffizielle Deutsch-Patch ist entfernt, das Spiel ist wieder im Original." + (rest.Count == 0 ? "" : "\nDiese Dateien wurden seit dem Einbau geändert und deshalb nicht angefasst:\n" + string.Join("\n", rest.Take(8).ToArray()) + (rest.Count > 8 ? "\n... und " + (rest.Count - 8) + " weitere" : ""));
    }
    static bool Neu(string z) { return z.Contains(@"\dat_de\") || z.Contains(@"\D3D11_de\") || z.Contains(@"\I_NOTE_HILF") || z.EndsWith(@"\I_HILF_DE.pkg") || z.EndsWith("ed8_2_PC_DE.exe", StringComparison.OrdinalIgnoreCase); }
    // Ändert nur den Eintrag Language in der Einstellungsdatei des Spiels. Fehlt die Datei (Spiel noch nie gestartet), ist "German" im Launcher schon vorausgewählt.
    static bool Sprache(string wert, string nur) {
        try {
            string l = Environment.GetEnvironmentVariable("LOCALAPPDATA"); if (string.IsNullOrEmpty(l)) l = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string f = Path.Combine(l, @"TrailsOfColdSteel2\settings.xml"); if (!File.Exists(f)) return false;
            var k = Encoding.GetEncoding(28591); string t = k.GetString(File.ReadAllBytes(f)); var m = Regex.Match(t, "<Language>([^<]*)</Language>");
            if (!m.Success || nur != null && m.Groups[1].Value != nur) return false;
            string n = t.Substring(0, m.Groups[1].Index) + wert + t.Substring(m.Groups[1].Index + m.Groups[1].Length); if (n != t) Schreiben(f, k.GetBytes(n)); return true;
        } catch { return false; }
    }
    public static string Suchen() {
        var l = new List<string>();
        try { string s = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null) as string;
            if (s != null) { l.Add(s); string v = Path.Combine(s, @"steamapps\libraryfolders.vdf"); if (File.Exists(v)) foreach (Match m in Regex.Matches(File.ReadAllText(v), "\"path\"\\s+\"([^\"]+)\"")) l.Add(m.Groups[1].Value.Replace(@"\\", @"\")); } } catch { }
        var k = l.Select(x => Path.Combine(x.Replace('/', '\\'), @"steamapps\common\Trails of Cold Steel II")).ToList();
        try { using (var r = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\WOW6432Node\GOG.com\Games")) if (r != null) foreach (var n in r.GetSubKeyNames()) using (var u = r.OpenSubKey(n)) { var q = u.GetValue("path") as string; if (q != null) k.Add(q); } } catch { }
        return k.FirstOrDefault(x => File.Exists(Path.Combine(x, Spiel)) && File.Exists(Path.Combine(x, "Sen2Launcher.exe"))) ?? "";
    }
}

class Fenster : Form {
    TextBox ordner = new TextBox(); Button such = new Button(), ein = new Button(), aus = new Button(); ProgressBar bal = new ProgressBar(); Label info = new Label(); CheckBox[] haken = Patch.Texte.Select(x => new CheckBox { Text = x, Checked = true }).ToArray(); string geladen;
    float k; int S(int v) { return (int)Math.Round(v * k); }
    // Alle Maße folgen der Windows-Skalierung, Höhen kommen aus der tatsächlichen Textgröße.
    public Fenster(float faktor, string start) {
        if (faktor > 0) k = faktor; else using (var g = Graphics.FromHwnd(IntPtr.Zero)) k = g.DpiX / 96f;
        AutoScaleMode = AutoScaleMode.None; Text = "Trails of Cold Steel II – Inoffizieller Deutsch-Patch " + Program.Version; Font = new Font("Segoe UI", 13.3f * k, GraphicsUnit.Pixel);
        FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen; try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        int r = S(24), b = S(640), y = S(18);
        var kopf = new Label { Text = "Inoffizieller Deutsch-Patch für Trails of Cold Steel II", Font = new Font("Segoe UI Semibold", 20f * k, GraphicsUnit.Pixel) };
        var erkl = new Label { Text = "Übersetzt Dialoge, Menüs, Beschreibungen, Bücher und Hilfeseiten.\nDu brauchst dein eigenes Spiel: Der Patch enthält keine Spieldateien und erzeugt die deutsche Version aus deinen Originalen. Englisch bleibt weiter auswählbar." };
        var l = new Label { Text = "Spielordner" }; var w = new Label { Text = "Was soll deutsch sein? Alles andere bleibt englisch." };
        Controls.AddRange(new Control[] { kopf, erkl, l, ordner, such, w }); Controls.AddRange(haken); Controls.AddRange(new Control[] { ein, aus, bal, info }); AcceptButton = ein;
        foreach (var t in new[] { kopf, erkl, l }) { t.Margin = t.Padding = Padding.Empty; t.AutoSize = false; int h = t.GetPreferredSize(new Size(b, 0)).Height + S(2); t.SetBounds(r - S(2), y, b + S(4), h); y += h + S(t == kopf ? 6 : t == erkl ? 14 : 4); }
        such.Text = "Ändern ..."; ein.Text = "Erneut installieren"; aus.Text = "Patch entfernen";
        Func<Button, int> br = delegate (Button q) { return TextRenderer.MeasureText(q.Text, Font).Width + S(32); }; int hoch = Math.Max(S(32), TextRenderer.MeasureText("Äg", Font).Height + S(14));
        int bs = br(such); ordner.SetBounds(r, y + (hoch - ordner.PreferredHeight) / 2, b - bs - S(10), ordner.PreferredHeight); such.SetBounds(r + b - bs, y, bs, hoch); y += hoch + S(14);
        w.Margin = w.Padding = Padding.Empty; int hw = w.GetPreferredSize(new Size(b, 0)).Height + S(2); w.SetBounds(r - S(2), y, b + S(4), hw); y += hw + S(4);
        foreach (var h in haken) { int hh = Math.Max(h.GetPreferredSize(Size.Empty).Height, S(24)); h.SetBounds(r, y, b, hh); y += hh; h.CheckedChanged += delegate { Zeige(); }; } y += S(14);
        int be = Math.Max(br(ein), br(aus)); ein.SetBounds(r, y, be, hoch); aus.SetBounds(r + be + S(10), y, be, hoch); y += hoch + S(16);
        bal.SetBounds(r, y, b, S(10)); y += S(20); int hi = TextRenderer.MeasureText("Äg", Font).Height * 2 + S(4); info.SetBounds(r - S(2), y, b + S(4), hi); y += hi + S(10); ClientSize = new Size(b + 2 * r, y);
        ordner.TextChanged += delegate { Zeige(); }; ein.Click += delegate { Los(true); }; aus.Click += delegate { Los(false); };
        such.Click += delegate { using (var d = new FolderBrowserDialog { Description = "Ordner wählen, in dem Sen2Launcher.exe liegt", SelectedPath = ordner.Text }) if (d.ShowDialog(this) == DialogResult.OK) ordner.Text = d.SelectedPath; };
        ordner.Text = start ?? Patch.Suchen(); Zeige();
    }
    void Zeige() {
        string g = ordner.Text.Trim(); bool da = false, inst = false; try { da = File.Exists(Path.Combine(g, Patch.Spiel)); inst = da && Patch.Installiert(g); } catch { }
        if (g != geladen) { geladen = g; var v = Patch.Auswahl(g); for (int i = 0; i < haken.Length; i++) haken[i].Checked = v[i]; }
        bool etwas = haken.Any(x => x.Checked); ein.Enabled = da && etwas; aus.Enabled = inst; ein.Text = inst ? "Erneut installieren" : "Installieren";
        info.Text = g == "" ? "Das Spiel wurde nicht automatisch gefunden. Bitte wähle den Ordner aus." : !da ? "In diesem Ordner liegt kein Trails of Cold Steel II." : !etwas ? "Bitte wähle mindestens einen Bereich aus." : inst ? "Der inoffizielle Deutsch-Patch ist installiert. Zum Ändern der Auswahl: Haken setzen und erneut installieren." : "Spiel gefunden. Bereit zum Installieren.";
    }
    void Los(bool rein) {
        string g = ordner.Text.Trim(); var wahl = haken.Select(x => x.Checked).ToArray(); foreach (Control c in new Control[] { ordner, such, ein, aus }.Concat(haken)) c.Enabled = false; info.Text = rein ? "Wird installiert ..." : "Wird entfernt ..."; ControlBox = false;
        new Thread(delegate () {
            string t; bool ok = false; int alt = -1; Action<int> f = delegate (int x) { if (x != alt) { alt = x; BeginInvoke((Action)delegate { bal.Value = Math.Min(100, x); }); } };
            try { t = rein ? Patch.Installieren(g, f, wahl) : Patch.Entfernen(g, f); ok = true; } catch (Exception e) { t = Program.Klartext(e); }
            BeginInvoke((Action)delegate { ControlBox = true; ordner.Enabled = such.Enabled = true; foreach (var h in haken) h.Enabled = true; bal.Value = 0; geladen = null; Zeige(); MessageBox.Show(this, t, Text, MessageBoxButtons.OK, ok ? MessageBoxIcon.Information : MessageBoxIcon.Warning); });
        }) { IsBackground = false }.Start();
    }
}

static class Program {
    public static string Version { get { var v = Assembly.GetExecutingAssembly().GetName().Version; return v.Major + "." + v.Minor; } }
    public static string Klartext(Exception e) {
        if (e is Meldung) return e.Message;
        if (e is UnauthorizedAccessException) return "Windows erlaubt keine Änderungen in diesem Ordner. Starte den Patch per Rechtsklick mit \"Als Administrator ausführen\".\n\n" + e.Message;
        return "Es ist ein Fehler aufgetreten: " + e.Message + "\n\nWurde schon mit dem Schreiben begonnen, starte den Patch einfach noch einmal.";
    }
    // Ohne Fenster: Patch.exe /installieren "Ordner" [Protokoll]   oder   /entfernen "Ordner" [Protokoll]
    // Beim Installieren zusätzlich möglich: /nur=dialoge,menues,beschreibungen,buecher,hilfe (ohne Angabe wird alles übersetzt)
    [STAThread] static int Main(string[] a) {
        string nur = a.FirstOrDefault(x => x.StartsWith("/nur=")); a = a.Where(x => !x.StartsWith("/nur=")).ToArray();
        if (a.Length >= 2 && (a[0] == "/installieren" || a[0] == "/entfernen")) {
            string t; int r = 0; try { t = a[0] == "/installieren" ? Patch.Installieren(a[1], delegate { }, nur == null ? Patch.Namen.Select(x => true).ToArray() : Patch.Lies(nur.Substring(5))) : Patch.Entfernen(a[1], delegate { }); } catch (Exception e) { t = Klartext(e); r = 1; }
            if (a.Length > 2) File.WriteAllText(a[2], t, Encoding.UTF8); return r;
        }
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); 
        if (a.Length == 4 && a[0] == "/bild") {   // nur zum Prüfen des Fensters: /bild Datei.png Prozent "Ordner"
            using (var f = new Fenster(int.Parse(a[2]) / 100f, a[3])) { f.StartPosition = FormStartPosition.Manual; f.Location = new Point(-9000, -9000); f.ShowInTaskbar = false; f.Show(); Application.DoEvents(); using (var i = new Bitmap(f.Width, f.Height)) { f.DrawToBitmap(i, new Rectangle(0, 0, f.Width, f.Height)); i.Save(a[1]); } } return 0;
        }
        Application.Run(new Fenster(0, null)); return 0;
    }
}
