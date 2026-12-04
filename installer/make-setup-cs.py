# VLC RT: makes installer\Setup.cs from Notepad++ RT's Setup.cs (F:\npp-rt\src\npp-rt\installer\Setup.cs, itself made
# from 7-Zip RT's hardened AnyCPU WinForms installer), so all three keep the same safety code: verify the package
# before touching the folder, write each file as .new and swap, delete only files Setup owns, refuse system and
# personal folders, files-in-use check, self-deleting uninstall.exe. Every change is an exact replacement that must
# match once; the parts that differ (the look, the Explorer menu, "Open with" for media, texts) are replaced whole.
#   python -I installer\make-setup-cs.py <Notepad++ RT Setup.cs> <out Setup.cs>
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'branding'))
import filetypes
from accents import ACCENTS

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def sub(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('expected %d x %r, found %d' % (count, old[:90], n))
    s = s.replace(old, new)


def block(start, end, new):
    """replaces s[start marker .. end marker) (the end marker stays)"""
    global s
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


TYPEICONS = ' '.join('%s:%d' % (e, n) for n, _, exts, _ in filetypes.TYPES for e in exts.split())
EXTS = ' '.join(e for _, _, exts, _ in filetypes.TYPES for e in exts.split())

HEADER = '''// =============================================================================
//  VLC media player RT installer (Setup.cs) - made from Notepad++ RT's installer by vlc-rt installer\\make-setup-cs.py
//  (Notepad++ RT's came from 7-Zip RT's, that one from Venetium's, itself from hamed7ir/DroidFinestra's installer).
//
//  AnyCPU MSIL on .NET Framework 4.0 (Client Profile assemblies), so ONE exe runs on Windows RT 8.1 (its in-box
//  .NET 4.5.1), on Windows 10 ARM32 and on x86/x64 Windows. Per user: %LocalAppData%\\Programs\\VLC RT, no admin.
//  The payload is embedded as gzip resources ("payload/<file>.gz") listed with SHA-256 in payload.list.
//
//  What it sets up, all under HKEY_CURRENT_USER:
//   * the Explorer context menu "Play with VLC media player RT" / "Add to VLC media player RT's playlist": static
//     verbs (no shell extension DLL) for video and audio files (SystemFileAssociations\\video and \\audio, so they show
//     whatever app opens the file) and folders. When Explorer runs elevated (UAC turned off, or the built-in
//     Administrator account) the same keys go to HKLM\\Software\\Classes (Setup is elevated there too).
//   * "Open with" for video, audio and playlist files (VLC's own extension lists): a ProgID VLCRT.<ext> per type,
//     in each type's OpenWithProgids, plus Capabilities under RegisteredApplications. It never takes over a default
//     app (Windows' Default apps settings do that, if the user wants it).
//   * the Start menu shortcut, the uninstall entry, HKCU\\Software\\VLC RT\\Path.
//   * the look: an RT colour (VLC RT draws its whole interface dark in that colour, a little bigger for touch) or VLC
//     classic (VLC's own look and the orange cone): HKCU\\Software\\VLC RT\\Look, which VLC RT reads while its own
//     qt-rt-look option is "Setup's choice"; a qt-rt-look the user set in %AppData%\\vlc\\vlcrc is changed to match.
//   * the icons in the look's colour (VlcRT-icons.dll next to vlc.exe): shortcuts, "Open with" types, the menu
//     verbs, the uninstall entry. VLC RT points them again when its look changes (modules\\gui\\qt\\util\\vlcrt_look.cpp).
//  An existing install (the uninstall entry's folder) is found and offered as an update with its current choices.
//  Uninstall removes all of it again. The user's settings (%AppData%\\vlc) stay.
//
//  Kept from the hardened installer: verify the whole package before touching the folder, write each file as
//  .new and swap, delete only files Setup owns, refuse system/personal folders (SafeTarget), files-in-use check,
//  self-deleting uninstall.exe, close guard while installing, requirements check that never blocks installing.
//
//  Modes:
//    (no args)              install wizard (an update when VLC media player RT is installed already)
//    --check [out.txt]      requirements report (exit 0 ok, 1 something missing, 2 cannot run here)
//    --silent [dir] [--no-menu] [--no-openwith] [--desktop] [--colour <name>]   install without UI (colour: purple,
//                           blue, teal, green, orange, red, pink, gray, classic; default: keep). exit 0 ok, 4 in use,
//                           5 bad folder, 1 error
//    --uninstall <dir> [--silent]   remove it (files, shortcuts, menu, Open with, uninstall entry)
//    (run as uninstall.exe) confirm, then uninstall its own folder
// =============================================================================
'''
i = s.index('using System;')
s = HEADER + s[i:]

sub('namespace NotepadPlusPlusRtSetup', 'namespace VlcRtSetup')
sub('internal const string AppName = "Notepad++ RT";', 'internal const string AppName = "VLC media player RT";')
sub('internal const string InstallFolderName = "Notepad++ RT";', 'internal const string InstallFolderName = "VLC RT";')
sub(r'internal const string UninstallKey = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\Notepad++ RT";',
    r'internal const string UninstallKey = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\VLC media player RT";')
sub(r'internal const string AppKey = @"Software\Notepad++ RT";', r'internal const string AppKey = @"Software\VLC RT";')
sub('internal const string ShortcutDesc = "Notepad++ RT - Notepad++ for ARM32 Windows";',
    'internal const string ShortcutDesc = "VLC media player RT - VLC media player with the RT looks";')
sub('internal const string ExeName = "notepad++.exe";', 'internal const string ExeName = "vlc.exe";')
sub('internal static readonly string[] ProcessNames = { "notepad++", "gup" };',
    'internal static readonly string[] ProcessNames = { "vlc" };')
sub('Its files, Start menu shortcut, context menu and \\"Open with\\" entries are removed. Your settings and backups (%AppData%\\\\Notepad++ RT) stay.',
    'Its files, Start menu shortcut, context menu and \\"Open with\\" entries are removed. Your settings (%AppData%\\\\vlc) stay.')
sub("/// <summary>The Start menu's Programs folder (the shortcut goes straight in, like upstream Notepad++'s).</summary>",
    "/// <summary>The Start menu's Programs folder (the shortcut goes straight in).</summary>")

# ── the look ───────────────────────────────────────────────────────────────────────────────────────────────────
names = ', '.join('"%s"' % label for _, label, _ in ACCENTS)
rgbs = ', '.join('0x%06x' % a for _, _, a in ACCENTS)
from accents import palette
windows = ', '.join('0x%06x' % palette(a)['window'] for _, _, a in ACCENTS)
COLOURS = '''/// <summary>The look: the RT colours of VLC RT (modules\\gui\\qt\\util\\vlcrt_tones.h, branding\\accents.py: the same
    /// table as 7-Zip RT and Notepad++ RT) or VLC classic (VLC's own look and the orange cone). VLC RT's option
    /// qt-rt-look is "Setup's choice" (-1) until the user picks a look in its preferences; then it reads
    /// HKCU\\Software\\VLC RT\\Look, which Setup writes. A qt-rt-look the user set (vlcrc) is changed to match.</summary>
    internal static class Colours
    {
        internal static readonly string[] Names = { ''' + names + ''',
                                                    "VLC classic (VLC's own look and icon)" };
        internal static readonly int[] Rgb = { ''' + rgbs + ''', 0xe47601 };
        // the window colour of each look (branding\\accents.py palette()), for the preview
        private static readonly int[] WindowRgb = { ''' + windows + ''', 0xf0f0f0 };
        internal const int Classic = 8;

        internal static Color ColorOf(int rgb) { return Color.FromArgb((rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255); }

        internal static string Vlcrc()
        {
            return Path.Combine(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "vlc"), "vlcrc");
        }

        /// <summary>qt-rt-look in the user's vlcrc when it is set (0-8), else -1.</summary>
        private static int VlcrcLook()
        {
            try
            {
                string p = Vlcrc();
                if (!File.Exists(p)) return -1;
                foreach (var line in File.ReadAllLines(p, Encoding.UTF8))
                    if (line.StartsWith("qt-rt-look=", StringComparison.Ordinal))
                    {
                        int v;
                        if (int.TryParse(line.Substring(11).Trim(), out v) && v >= 0 && v <= Classic) return v;
                    }
            }
            catch { }
            return -1;
        }

        /// <summary>The look VLC RT shows now: the one set in its preferences, else Setup's, else -1 (none yet).</summary>
        internal static int Saved()
        {
            int v = VlcrcLook();
            if (v >= 0) return v;
            try
            {
                using (var k = Registry.CurrentUser.OpenSubKey(Program.AppKey))
                {
                    object o = k != null ? k.GetValue("Look") : null;
                    if (o is int && (int)o >= 0 && (int)o <= Classic) return (int)o;
                }
            }
            catch { }
            return -1;
        }

        /// <summary>HKCU\\Software\\VLC RT\\Look, and qt-rt-look in the user's vlcrc when the user had set one there
        /// (VLC RT is closed while Setup runs: InUse). dir: unused, the look lives in the registry.</summary>
        internal static void Save(string dir, int colour)
        {
            using (var k = Registry.CurrentUser.CreateSubKey(Program.AppKey)) k.SetValue("Look", colour, RegistryValueKind.DWord);
            try
            {
                string p = Vlcrc();
                if (!File.Exists(p)) return;
                var lines = File.ReadAllLines(p, Encoding.UTF8);
                bool changed = false;
                for (int i = 0; i < lines.Length; i++)
                    if (lines[i].StartsWith("qt-rt-look=", StringComparison.Ordinal) && lines[i] != "qt-rt-look=" + colour)
                    {
                        lines[i] = "qt-rt-look=" + colour;
                        changed = true;
                    }
                if (changed) File.WriteAllLines(p, lines, new UTF8Encoding(false));
            }
            catch { }
        }

        /// <summary>A preset by number (0-8) or by the first word of its name ("blue", "grey", "classic"), else -1.</summary>
        internal static int Parse(string s)
        {
            s = (s ?? "").Trim().ToLowerInvariant();
            int n;
            if (int.TryParse(s, out n)) return n >= 0 && n < Names.Length ? n : -1;
            if (s == "grey") s = "gray";
            if (s == "vlc" || s == "light") s = "classic";
            for (int i = 0; i < Names.Length; i++)
            {
                string first = Names[i].Split(' ')[0].ToLowerInvariant();
                if (first == s || (i == Classic && s == "classic")) return i;
            }
            return -1;
        }

        // ── the icons: VlcRT-icons.dll next to vlc.exe (branding\\make-icon-sets.py) has the program icon and the file
        // type icons in every look: colour c (these presets, Classic = 8, the original cone) has the program icon at
        // resource id (c + 1) * 100 + 99 and file type icon n at (c + 1) * 100 + n (branding\\filetypes.py).
        internal const string IconsDll = "VlcRT-icons.dll";
        internal const int AppIcon = 99, GenericIcon = 17;
        private const string TypeIcons = "''' + TYPEICONS + '''";   // ext:n ... (made from filetypes.py)

        internal static int IconId(int colour, int n) { return (colour + 1) * 100 + n; }

        /// <summary>The file type icon of an extension (without the dot), GenericIcon when it has none of its own.</summary>
        internal static int TypeIcon(string ext)
        {
            string key = " " + ext.ToLowerInvariant() + ":";
            int i = (" " + TypeIcons).IndexOf(key, StringComparison.Ordinal);
            if (i < 0) return GenericIcon;
            string rest = TypeIcons.Substring(i + key.Length - 1);
            int end = rest.IndexOf(' ');
            int n;
            return int.TryParse(end < 0 ? rest : rest.Substring(0, end), out n) ? n : GenericIcon;
        }

        /// <summary>An icon location for the registry: icon n of the colour in VlcRT-icons.dll, or vlc.exe's own icon
        /// when the folder has no VlcRT-icons.dll. quoted: "path",index (DefaultIcon), else path,index.</summary>
        internal static string IconValue(string dir, int colour, int n, bool quoted)
        {
            string dll = Path.Combine(dir, IconsDll);
            bool ours = colour >= 0 && colour <= Classic && File.Exists(dll);
            string path = ours ? dll : Path.Combine(dir, Program.ExeName);
            string index = ours ? "-" + IconId(colour, n) : "0";
            return (quoted ? "\\"" + path + "\\"" : path) + "," + index;
        }

        /// <summary>The program icon of the colour, for a shortcut (index: minus the resource id).</summary>
        internal static void AppIconLocation(string dir, int colour, out string path, out int index)
        {
            string dll = Path.Combine(dir, IconsDll);
            if (colour >= 0 && colour <= Classic && File.Exists(dll)) { path = dll; index = -IconId(colour, AppIcon); }
            else { path = Path.Combine(dir, Program.ExeName); index = 0; }
        }

        /// <summary>The colour of the icons (HKCU\\Software\\VLC RT\\IconColour), -1 when none is saved.</summary>
        internal static int SavedIconColour()
        {
            try
            {
                using (var k = Registry.CurrentUser.OpenSubKey(Program.AppKey))
                {
                    object v = k != null ? k.GetValue("IconColour") : null;
                    if (v is int && (int)v >= 0 && (int)v <= Classic) return (int)v;
                }
            }
            catch { }
            return -1;
        }

        internal static void SaveIconColour(int colour)
        {
            using (var k = Registry.CurrentUser.CreateSubKey(Program.AppKey)) k.SetValue("IconColour", colour, RegistryValueKind.DWord);
        }

        /// <summary>The program icon in a colour, for the wizard's preview: the cone's orange takes the colour's hue,
        /// as make-icon-sets.py makes VlcRT-icons.dll. Classic: as it is.</summary>
        internal static Bitmap Tint(Image src, int colour)
        {
            var bmp = new Bitmap(src);
            if (colour < 0 || colour >= Classic) return bmp;
            double ah, asat, al;
            ToHsl(Rgb[colour], out ah, out asat, out al);
            for (int y = 0; y < bmp.Height; y++)
                for (int x = 0; x < bmp.Width; x++)
                {
                    Color p = bmp.GetPixel(x, y);
                    if (p.A == 0) continue;
                    double h, s, l;
                    ToHsl((p.R << 16) | (p.G << 8) | p.B, out h, out s, out l);
                    if (s < 0.25 || h < 5 || h > 50) continue;
                    int c = FromHsl(ah, s * asat, l);
                    bmp.SetPixel(x, y, Color.FromArgb(p.A, (c >> 16) & 255, (c >> 8) & 255, c & 255));
                }
            return bmp;
        }

        private static void ToHsl(int rgb, out double h, out double s, out double l)
        {
            double r = ((rgb >> 16) & 255) / 255.0, g = ((rgb >> 8) & 255) / 255.0, b = (rgb & 255) / 255.0;
            double max = Math.Max(r, Math.Max(g, b)), min = Math.Min(r, Math.Min(g, b)), d = max - min;
            l = (max + min) / 2;
            if (d < 1e-9) { h = 0; s = 0; return; }
            s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
            if (max == r) h = 60 * ((g - b) / d) + (g < b ? 360 : 0);
            else if (max == g) h = 60 * ((b - r) / d) + 120;
            else h = 60 * ((r - g) / d) + 240;
        }

        private static int FromHsl(double h, double s, double l)
        {
            s = Math.Max(0, Math.Min(1, s));
            l = Math.Max(0, Math.Min(1, l));
            double c = (1 - Math.Abs(2 * l - 1)) * s, hp = (h % 360 + 360) % 360 / 60, x = c * (1 - Math.Abs(hp % 2 - 1));
            double r = 0, g = 0, b = 0;
            if (hp < 1) { r = c; g = x; } else if (hp < 2) { r = x; g = c; } else if (hp < 3) { g = c; b = x; }
            else if (hp < 4) { g = x; b = c; } else if (hp < 5) { r = x; b = c; } else { r = c; b = x; }
            double m = l - c / 2;
            return ((int)Math.Round((r + m) * 255) << 16) | ((int)Math.Round((g + m) * 255) << 8) | (int)Math.Round((b + m) * 255);
        }

        /// <summary>A small picture of the look: a player window, its video area, the seek bar in the accent and a
        /// row of buttons.</summary>
        internal static Bitmap Preview(int colour)
        {
            var bmp = new Bitmap(64, 48);
            using (var g = Graphics.FromImage(bmp))
            {
                bool light = colour == Classic;
                Color win = ColorOf(WindowRgb[colour]);
                g.Clear(win);
                using (var v = new SolidBrush(Color.Black)) g.FillRectangle(v, 0, 6, 64, 26);
                using (var m = new SolidBrush(light ? Color.FromArgb(0xc8, 0xc8, 0xc8) : Color.FromArgb(60, 255, 255, 255))) g.FillRectangle(m, 4, 35, 56, 3);
                using (var a = new SolidBrush(light ? Color.FromArgb(0x32, 0x9c, 0xff) : ColorOf(Rgb[colour]))) g.FillRectangle(a, 4, 35, 34, 3);
                using (var b = new SolidBrush(light ? Color.FromArgb(0x74, 0x74, 0x74) : Color.FromArgb(0xd9, 0xcc, 0xf2)))
                    for (int i = 0; i < 4; i++) g.FillRectangle(b, 4 + i * 9, 41, 6, 5);
                using (var menu = new SolidBrush(light ? Color.FromArgb(0xff, 0xff, 0xff) : Color.FromArgb(40, 255, 255, 255))) g.FillRectangle(menu, 0, 0, 64, 6);
                using (var p = new Pen(light ? Color.FromArgb(0xa0, 0xa0, 0xa0) : Color.FromArgb(0x4a, 0x13, 0x88))) g.DrawRectangle(p, 0, 0, 63, 47);
            }
            return bmp;
        }
    }

    '''
block('/// <summary>The look: the RT colours of Notepad++ RT\'s dark mode', '/// <summary>Elevated processes: everything with UAC', COLOURS)

sub('Fix = "Use the Notepad++ RT Setup for this PC\'s processor."',
    'Fix = "Use the VLC media player RT Setup for this PC\'s processor."')
sub('foreach (var name in new[] { Program.ExeName, @"updater\\gup.exe" })',
    'foreach (var name in new[] { Program.ExeName, "libvlc.dll" })')
sub("/// <summary>Null when no Notepad++ RT program runs from <paramref name=\"dir\"/>, else a sentence saying one does.\n"
    "        /// They are the user's to close; nothing is ever killed. (Explorer holding NppShellRT.dll is fine: Setup renames\n"
    "        /// that file instead.)</summary>",
    "/// <summary>Null when no VLC media player RT runs from <paramref name=\"dir\"/>, else a sentence saying one does.\n"
    "        /// They are the user's to close; nothing is ever killed.</summary>")

# ── the Explorer menu: static verbs instead of a shell extension DLL ────────────────────────────────────────────
SHELL = '''internal static class ShellExt
    {
        private const string Classes = @"Software\\Classes\\";
        // video and audio files (whatever app opens them: perceived types), and folders, as official VLC's installer
        private static readonly string[] Targets = { @"SystemFileAssociations\\video", @"SystemFileAssociations\\audio", "Directory" };
        private const string PlayVerb = "VLCRT.Play", AddVerb = "VLCRT.Enqueue";

        /// <summary>Per user (HKCU), as a rule. An elevated Explorer - UAC turned off, or the built-in Administrator
        /// account - does not read per-user classes for its menus, so there the same keys go to HKLM; Setup started
        /// from that Explorer is elevated too, so it can write them.</summary>
        internal static bool MachineWide()
        {
            return Elevation.IsShellElevated() && Elevation.IsProcessElevated();
        }

        /// <summary>The verbs, with the program icon in the look's colour (VLC RT points it again when its look
        /// changes).</summary>
        internal static void Register(string dir, int iconColour)
        {
            bool machine = MachineWide();
            if (machine) UnregisterIn(Registry.CurrentUser);   // would only be in the way
            RegistryKey root = machine ? Registry.LocalMachine : Registry.CurrentUser;
            string exe = Path.Combine(dir, Program.ExeName);
            string icon = Colours.IconValue(dir, iconColour, Colours.AppIcon, false);
            foreach (var t in Targets)
            {
                using (var k = root.CreateSubKey(Classes + t + @"\\shell\\" + PlayVerb))
                {
                    k.SetValue("MUIVerb", "Play with " + Program.AppName);
                    k.SetValue("Icon", icon);
                    using (var c = k.CreateSubKey("command")) c.SetValue("", "\\"" + exe + "\\" --started-from-file --no-playlist-enqueue \\"%1\\"");
                }
                using (var k = root.CreateSubKey(Classes + t + @"\\shell\\" + AddVerb))
                {
                    k.SetValue("MUIVerb", "Add to " + Program.AppName + "'s playlist");
                    k.SetValue("Icon", icon);
                    using (var c = k.CreateSubKey("command")) c.SetValue("", "\\"" + exe + "\\" --started-from-file --playlist-enqueue \\"%1\\"");
                }
            }
        }

        /// <summary>The vlc.exe the verbs start (per user, else machine-wide), or null.</summary>
        internal static string RegisteredExe()
        {
            string cmd = Reg.Default(Classes + Targets[0] + @"\\shell\\" + PlayVerb + @"\\command");
            if (cmd == null)
                try { using (var k = Registry.LocalMachine.OpenSubKey(Classes + Targets[0] + @"\\shell\\" + PlayVerb + @"\\command")) cmd = k != null ? k.GetValue("") as string : null; }
                catch { }
            if (string.IsNullOrEmpty(cmd) || cmd[0] != '"') return null;
            int end = cmd.IndexOf('"', 1);
            return end > 1 ? cmd.Substring(1, end - 1) : null;
        }

        /// <summary>Both registrations: per user, and machine-wide (that needs admin rights, which an elevated
        /// Explorer's uninstall has; only VLC RT's own verbs, the shared parent keys stay).</summary>
        internal static void Unregister()
        {
            UnregisterIn(Registry.CurrentUser);
            try { UnregisterIn(Registry.LocalMachine); } catch { }
        }

        private static void UnregisterIn(RegistryKey root)
        {
            foreach (var t in Targets)
                foreach (var v in new[] { PlayVerb, AddVerb })
                    try { root.DeleteSubKeyTree(Classes + t + @"\\shell\\" + v, false); } catch { }
            if (root == Registry.CurrentUser)
                foreach (var t in Targets)
                {
                    Reg.DeleteIfEmpty(Classes + t + @"\\shell");
                    Reg.DeleteIfEmpty(Classes + t);
                }
            Reg.DeleteIfEmpty(Classes + "SystemFileAssociations");
        }
    }

    '''
block('internal static class ShellExt', '// ── "Open with": a ProgID Notepad++RT.<ext>', SHELL)
sub('// ── the Explorer context menu: NppShellRT.dll, the same keys as its DllRegisterServer',
    '// ── the Explorer context menu: static verbs "Play with" / "Add to playlist"')

# ── "Open with" for media ──────────────────────────────────────────────────────────────────────────────────────
sub('// ── "Open with": a ProgID Notepad++RT.<ext> per text/code type, never the default app',
    '// ── "Open with": a ProgID VLCRT.<ext> per video, audio and playlist type, never the default app')
sub('private const string Prefix = "Notepad++RT.";', 'private const string Prefix = "VLCRT.";')
sub('private const string NppProgId = "Notepad++RT_file";   // Notepad++ RT\'s own Preferences > File Association',
    'private const string NppProgId = "VLCRT._own";   // (Notepad++ RT\'s own-associations name; VLC RT has none)')
i = s.index('private const string Exts = "txt log ini')
j = s.index(';', i)
s = s[:i] + 'private const string Exts = "' + EXTS + '"' + s[j:]
sub('/// <summary>iconColour: the look whose icons the types get (Colours: NppRT-icons.dll).</summary>',
    '/// <summary>iconColour: the look whose icons the types get (Colours: VlcRT-icons.dll).</summary>')
sub('cap.SetValue("ApplicationDescription", "Notepad++ RT, Notepad++ for ARM32 Windows (unofficial port of Notepad++ by Don Ho)");',
    'cap.SetValue("ApplicationDescription", "VLC media player RT, VLC media player with the RT looks (unofficial port of VLC by VideoLAN)");')
sub('k.SetValue("", t.ToUpperInvariant() + " file");', 'k.SetValue("", t.ToUpperInvariant() + " media file");')
sub('using (var c = k.CreateSubKey(@"shell\\open\\command")) c.SetValue("", "\\"" + exe + "\\" \\"%1\\"");',
    'using (var c = k.CreateSubKey(@"shell\\open\\command")) c.SetValue("", "\\"" + exe + "\\" --started-from-file \\"%1\\"");')
sub('/// <summary>The notepad++.exe the Notepad++RT.txt ProgID opens, or null.</summary>',
    '/// <summary>The vlc.exe the VLCRT.mp4 ProgID opens, or null.</summary>')
sub('string cmd = Reg.Default(Classes + Prefix + @"txt\\shell\\open\\command");',
    'string cmd = Reg.Default(Classes + Prefix + @"mp4\\shell\\open\\command");')
sub('/// <summary>Removes every Notepad++RT.* ProgID, its OpenWithProgids values, a default set to one of them, and\n'
    '        /// Notepad++ RT\'s own Notepad++RT_file associations (made in its Preferences) when they point into dir.</summary>',
    '/// <summary>Removes every VLCRT.* ProgID, its OpenWithProgids values and a default set to one of them.</summary>')
sub('foreach (var p in new[] { NppProgId, "Notepad++RT_backup" })', 'foreach (var p in new[] { NppProgId })')

# ── installer, uninstaller, texts ─────────────────────────────────────────────────────────────────────────────
sub('// ── files Explorer still has loaded (NppShellRT.dll): renamed *.rtold, deleted at the next sign-in',
    '// ── files still in use on an update: renamed *.rtold, deleted at the next sign-in')
sub('private const string ValueName = "Notepad++ RT clean-up";', 'private const string ValueName = "VLC media player RT clean-up";')
sub('// PASS 2 - each file as <name>.new, verified, then swapped in. A file Explorer has loaded (NppShellRT.dll on an\n'
    '            // upgrade) cannot be deleted, but it can be renamed: it goes to *.rtold and is removed at the next sign-in.',
    '// PASS 2 - each file as <name>.new, verified, then swapped in. A file in use on an upgrade cannot be deleted,\n'
    '            // but it can be renamed: it goes to *.rtold and is removed at the next sign-in.')
sub("// the look: the one chosen; else the user's own stays (a first start gets the package's config.model.xml)",
    "// the look: the one chosen; else the user's own stays (VLC RT without one: Kodi RT purple)")
sub('string dll = Path.Combine(targetDir, "NppShellRT.dll");\n'
    '            if (opt.Menu && File.Exists(dll)) ShellExt.Register(dll);\n'
    '            else if (Uninstaller.Inside(ShellExt.RegisteredDll(), targetDir)) ShellExt.Unregister();',
    'if (opt.Menu) ShellExt.Register(targetDir, icons);\n'
    '            else if (Uninstaller.Inside(ShellExt.RegisteredExe(), targetDir)) ShellExt.Unregister();')
sub('k.SetValue("Comments", "unofficial ARM32 port of Notepad++ by Don Ho; " + Info.Flavor + " package");',
    'k.SetValue("Comments", "unofficial port of VLC media player by VideoLAN; " + Info.Flavor + " package");')
sub('k.SetValue("URLInfoAbout", "https://github.com/hamed7ir/npp-rt");', 'k.SetValue("URLInfoAbout", "https://github.com/hamed7ir/vlc-rt");')
sub('// only what points INTO this folder: another copy of Notepad++ RT may own the same names',
    '// only what points INTO this folder: another copy of VLC media player RT may own the same names')
sub('if (Inside(ShellExt.RegisteredDll(), dir)) ShellExt.Unregister();', 'if (Inside(ShellExt.RegisteredExe(), dir)) ShellExt.Unregister();')
sub("// an update: Notepad++ RT is installed already (the uninstall entry's folder) - keep its folder and choices",
    "// an update: VLC media player RT is installed already (the uninstall entry's folder) - keep its folder and choices")
sub('_keepItem = saved < 0 && Colours.HasUserConfig();', '_keepItem = false;   // VLC RT always has a look (Kodi RT purple without one)')
sub(': "unofficial ARM32 port of Notepad++ by Don Ho - per user, no admin needed";',
    ': "unofficial port of VLC media player by VideoLAN - per user, no admin needed";')
sub('bool menuOn = existing == null || Uninstaller.Inside(ShellExt.RegisteredDll(), existing);',
    'bool menuOn = existing == null || Uninstaller.Inside(ShellExt.RegisteredExe(), existing);')
sub('Text = "Add \\"Edit with Notepad++ RT\\" to the Explorer context menu"',
    'Text = "Add \\"Play with VLC media player RT\\" to the Explorer context menu (videos, music, folders)"')
sub('Text = "Add Notepad++ RT to \\"Open with\\" for text and code files (your default apps stay)"',
    'Text = "Add VLC media player RT to \\"Open with\\" for video, audio and playlist files (your default apps stay)"')
sub('Text = "theme and icons (Preferences > Dark Mode can change it)"',
    'Text = "look and icons (Tools > Preferences > Interface can change it)"')
sub('Open Notepad++ RT now?', 'Open VLC media player RT now?')
sub('/// <summary>The Notepad++ RT this user has installed already', '/// <summary>The VLC media player RT this user has installed already')
sub('files in use: Notepad++ RT programs running from the install', 'files in use: VLC media player RT running from the install')

left = [m.group(0) for m in re.finditer(r'.{0,40}(Notepad|notepad|NppShell|NppRT|Don Ho|config\.model).{0,40}', s)]
left = [x for x in left if 'Notepad++ RT\'s installer' not in x and 'Notepad++ RT\'s came' not in x and "Notepad++ RT's own-associations" not in x
        and 'as 7-Zip RT and Notepad++ RT' not in x]
if left:
    sys.exit('left over:\n' + '\n'.join(left))
open(out, 'w', encoding='utf-8', newline='\r\n').write(s.replace('\r\n', '\n'))
print('wrote %s (%d lines)' % (out, s.count('\n')))
