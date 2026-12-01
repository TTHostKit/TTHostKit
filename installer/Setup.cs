// TT HostKit Setup: the double-click installer.
//
// A small Windows program with the app's files packed inside it. It unpacks them into the user's
// own Programs folder (no admin rights), then runs install.ps1, the same script the command-line
// route uses, so both routes end in the same install. Started with /uninstall it removes the app
// again and keeps the user's data and settings.
//
// Built by scripts/build_installer.py with the C# compiler that ships with Windows; nothing is
// downloaded to build it. It is not signed.
//
// Switches (for testing and silent installs):
//   /quiet        no window; install with the defaults
//   /dir=PATH     install somewhere else
//   /noregister   no shortcuts, start-up entry or uninstall entry (a test install)
//   /nolaunch     do not start the app at the end
//   /uninstall    remove the app
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("TT HostKit Setup")]
[assembly: AssemblyProduct("TT HostKit")]
[assembly: AssemblyCompany("KIT")]
[assembly: AssemblyDescription("TT HostKit Setup")]
[assembly: AssemblyCopyright("MIT licence. github.com/tthostkit/tthostkit")]
[assembly: AssemblyInformationalVersion("@VERSION@")]
[assembly: AssemblyVersion("@VERSION4@")]
[assembly: AssemblyFileVersion("@VERSION4@")]

static class Program
{
    public const string Name = "TT HostKit";
    public const string Id = "TTHostKit";
    public const string Version = "@VERSION@";
    public const string SetupName = "TTHostKit-Setup.exe";

    public static string Dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", Id);
    public static string OldDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "TikTokWatch");
    public static bool Quiet, NoRegister, NoLaunch, Stage2;

    [STAThread]
    static int Main(string[] args)
    {
        bool uninstall = false;
        foreach (string raw in args)
        {
            string a = raw.ToLowerInvariant();
            if (a == "/quiet") Quiet = true;
            else if (a == "/noregister") NoRegister = true;
            else if (a == "/nolaunch") NoLaunch = true;
            else if (a == "/uninstall") uninstall = true;
            else if (a == "/stage2") Stage2 = true;   // the uninstaller carrying on from its copy in Temp
            else if (a.StartsWith("/dir=")) Dir = Path.GetFullPath(raw.Substring(5).Trim('"'));
        }
        try { Directory.SetCurrentDirectory(Path.GetTempPath()); } catch { }  // never sit inside the folder being installed or removed
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        if (uninstall) return Uninstaller.Run();
        if (Quiet)
        {
            try { return Installer.Run(delegate(string s) { Console.WriteLine(s); }, true, true, Directory.Exists(OldDir)); }
            catch (Exception e) { Console.Error.WriteLine(e.Message); return 1; }
        }
        Application.Run(new SetupForm());
        return 0;
    }

    public static bool OldInstallFound()
    {
        // only a folder that really holds the old app
        return Directory.Exists(OldDir) && File.Exists(Path.Combine(OldDir, "launch.pyw")) && Directory.Exists(Path.Combine(OldDir, "tiktokwatch"));
    }
}

static class Installer
{
    // The folders an install owns. They are replaced whole, so a file a new version dropped does not linger.
    static readonly string[] Owned = { "tthostkit", "tiktokwatch", "scripts", "tests", "docs", ".github" };

    public static int Run(Action<string> show, bool desktop, bool autostart, bool removeOld)
    {
        string dir = Program.Dir;
        // everything said is also kept in a file, for when something goes wrong
        string logFile = Path.Combine(Path.GetTempPath(), "TTHostKit-Setup.log");
        try { File.WriteAllText(logFile, DateTime.Now.ToString("s") + " " + Program.Name + " " + Program.Version + Environment.NewLine); } catch { }
        object gate = new object();
        Action<string> say = delegate(string s)
        {
            lock (gate) { try { File.AppendAllText(logFile, s + Environment.NewLine); } catch { } }
            show(s);
        };
        say("Installing " + Program.Name + " " + Program.Version + " to " + dir);
        Directory.CreateDirectory(dir);
        // The app's own folders are replaced whole. That is only safe in a folder that is empty or already holds
        // this app: /dir= pointed at some other folder must not lose its "docs" or "tests".
        bool ours = (File.Exists(Path.Combine(dir, "launch.pyw")) || File.Exists(Path.Combine(dir, "TTHostKit-Setup.exe")) || Directory.Exists(Path.Combine(dir, ".venv")))
                    && (Directory.Exists(Path.Combine(dir, "tthostkit")) || Directory.Exists(Path.Combine(dir, "tiktokwatch")));
        bool empty = Directory.GetFileSystemEntries(dir).Length == 0;
        if (!ours && !empty)
            throw new InvalidOperationException("The folder " + dir + " is not empty and does not hold " + Program.Name
                                                + ". Choose an empty folder, so that nothing of yours is replaced.");
        StopApp(dir, say);
        foreach (string name in Owned)
        {
            string p = Path.Combine(dir, name);
            if (Directory.Exists(p)) Directory.Delete(p, true);
        }
        say("Unpacking the app");
        int n = 0;
        using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
        {
            if (s == null) throw new Exception("This setup file is damaged: the app's files are missing from it.");
            using (ZipArchive zip = new ZipArchive(s, ZipArchiveMode.Read))
            {
                foreach (ZipArchiveEntry e in zip.Entries)
                {
                    string rel = e.FullName.Replace('\\', '/');
                    int cut = rel.IndexOf('/');           // the archive wraps everything in one folder
                    if (cut < 0) continue;
                    rel = rel.Substring(cut + 1);
                    if (rel.Length == 0 || rel.Contains("..")) continue;
                    string dest = Path.Combine(dir, rel.Replace('/', Path.DirectorySeparatorChar));
                    if (rel.EndsWith("/")) { Directory.CreateDirectory(dest); continue; }
                    Directory.CreateDirectory(Path.GetDirectoryName(dest));
                    e.ExtractToFile(dest, true);
                    n++;
                }
            }
        }
        say(n + " files unpacked");
        try
        {
            string me = Assembly.GetExecutingAssembly().Location;
            string keep = Path.Combine(dir, Program.SetupName);
            if (!string.Equals(Path.GetFullPath(me), Path.GetFullPath(keep), StringComparison.OrdinalIgnoreCase)) File.Copy(me, keep, true);
        }
        catch (Exception e) { say("The uninstaller could not be copied: " + e.Message); }

        say("Setting up (the first time this downloads Python packages and can take several minutes)");
        StringBuilder a = new StringBuilder("-NoProfile -NonInteractive -ExecutionPolicy Bypass -File \"" + Path.Combine(dir, "install.ps1") + "\" -SkipTests");
        if (!desktop) a.Append(" -NoDesktop");
        if (!autostart) a.Append(" -NoAutostart");
        if (removeOld) a.Append(" -RemoveOld");
        if (Program.NoRegister) a.Append(" -NoRegister");
        if (Program.NoLaunch || Program.NoRegister) a.Append(" -NoLaunch");
        int code = RunHidden("powershell.exe", a.ToString(), dir, say);
        say(code == 0 ? "Done." : "Setup stopped with an error (code " + code + "). The lines above say why.");
        return code;
    }

    static void StopApp(string dir, Action<string> say)
    {
        // a running copy from this folder would keep its files open
        string ps = "Get-CimInstance Win32_Process -Filter \\\"Name='pythonw.exe' OR Name='python.exe'\\\" | Where-Object { $_.CommandLine -like '*" +
                    dir.Replace("'", "''") + "*launch.pyw*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue }";
        RunHidden("powershell.exe", "-NoProfile -NonInteractive -Command \"" + ps + "\"", null, delegate(string s) { });
    }

    public static int RunHidden(string exe, string args, string cwd, Action<string> say)
    {
        ProcessStartInfo si = new ProcessStartInfo(exe, args);
        si.UseShellExecute = false;
        si.CreateNoWindow = true;
        si.RedirectStandardOutput = true;
        si.RedirectStandardError = true;
        if (cwd != null) si.WorkingDirectory = cwd;
        using (Process p = new Process())
        {
            p.StartInfo = si;
            p.OutputDataReceived += delegate(object o, DataReceivedEventArgs e) { if (!string.IsNullOrWhiteSpace(e.Data)) say(e.Data.Trim()); };
            p.ErrorDataReceived += delegate(object o, DataReceivedEventArgs e) { if (!string.IsNullOrWhiteSpace(e.Data)) say(e.Data.Trim()); };
            p.Start();
            p.BeginOutputReadLine();
            p.BeginErrorReadLine();
            p.WaitForExit();
            return p.ExitCode;
        }
    }
}

static class Uninstaller
{
    public static int Run()
    {
        // the copy inside the install folder cannot delete its own folder: carry on from a copy in Temp
        string me = Assembly.GetExecutingAssembly().Location;
        string dir = Path.GetDirectoryName(me);
        string temp = Path.GetTempPath().TrimEnd('\\');
        if (!Program.Stage2)
        {
            if (!File.Exists(Path.Combine(dir, "install.ps1")))
            {
                MessageBox.Show("Run this from the folder " + Program.Name + " is installed in, or use Windows Settings > Apps.", Program.Name);
                return 1;
            }
            if (!Program.Quiet && MessageBox.Show("Remove " + Program.Name + " from this PC?\n\nYour recordings, data and settings are kept.",
                                                  "Uninstall " + Program.Name, MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return 0;
            string copy = Path.Combine(temp, "TTHostKit-Uninstall-" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".exe");
            File.Copy(me, copy, true);
            Process.Start(copy, "/uninstall /stage2 /dir=\"" + dir + "\"" + (Program.Quiet ? " /quiet" : "") + (Program.NoRegister ? " /noregister" : ""));
            return 0;
        }
        dir = Program.Dir;
        if (!File.Exists(Path.Combine(dir, "install.ps1")) || !Directory.Exists(Path.Combine(dir, "tthostkit"))) return 1;  // not an install: touch nothing
        if (!Program.NoRegister)  // a test install registered nothing, so there is nothing to take back
            Installer.RunHidden("powershell.exe", "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File \"" + Path.Combine(dir, "install.ps1") + "\" -Uninstall",
                            Path.GetTempPath(), delegate(string s) { });
        string problem = "";
        for (int i = 0; i < 6 && Directory.Exists(dir); i++)
        {
            try { Directory.Delete(dir, true); }
            catch (Exception e) { problem = e.Message; Thread.Sleep(500); }
        }
        if (Directory.Exists(dir))  // very long file paths defeat the delete above; Windows' own command copes with them
            Installer.RunHidden("cmd.exe", "/c rd /s /q \"\\\\?\\" + dir + "\"", Path.GetTempPath(), delegate(string s) { });
        if (!Program.Quiet)
        {
            if (Directory.Exists(dir)) MessageBox.Show(Program.Name + " was uninstalled, but its folder could not be removed:\n" + dir + "\n\n" + problem, Program.Name);
            else MessageBox.Show(Program.Name + " was removed. Your recordings, data and settings were kept.", Program.Name);
        }
        return Directory.Exists(dir) ? 1 : 0;
    }
}

class SetupForm : Form
{
    CheckBox desktop, autostart, removeOld;
    Button go, close;
    TextBox log;
    ProgressBar bar;
    Label status;
    bool done, busy;

    public SetupForm()
    {
        Text = Program.Name + " Setup";
        Font = new Font("Segoe UI", 9.5f);
        ClientSize = new Size(560, 464);
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(Assembly.GetExecutingAssembly().Location); } catch { }

        Label title = new Label();
        title.Text = Program.Name;
        title.Font = new Font("Segoe UI Semibold", 18f);
        title.SetBounds(22, 16, 500, 36);
        Label sub = new Label();
        sub.Text = "The live host's toolkit  ·  version " + Program.Version + "  ·  by KIT (@kit.surii)";
        sub.ForeColor = Color.DimGray;
        sub.SetBounds(24, 54, 520, 20);
        bool upgrade = File.Exists(Path.Combine(Program.Dir, "launch.pyw"));
        Label what = new Label();
        what.Text = (upgrade ? "This updates the copy already on this PC. Your settings, recordings and data are kept." :
                     "This installs the app for you only. No administrator rights are needed.") +
                    "\nThe first install downloads the parts the app runs on (Python packages, and Python and ffmpeg if this PC has none), so it needs the internet and a few minutes.";
        what.SetBounds(24, 84, 514, 62);

        desktop = Box("Put a shortcut on the Desktop", 152, true);
        autostart = Box("Start with Windows, in the tray (you can change this in Settings)", 176, true);
        removeOld = Box("Remove the old TikTok Watch program (its data and settings are kept)", 200, true);
        removeOld.Visible = Program.OldInstallFound();

        // what the app connects to, said before anything is installed
        LinkLabel privacy = new LinkLabel();
        privacy.Text = "No account and no telemetry. See what the app connects to: tthostkit.github.io/privacy.html";
        privacy.LinkArea = new LinkArea(59, 32);
        privacy.SetBounds(24, 228, 514, 20);
        privacy.LinkClicked += delegate { try { Process.Start("https://tthostkit.github.io/privacy.html"); } catch { } };
        status = new Label();
        status.SetBounds(24, 256, 514, 20);
        status.Text = "Ready to install to " + Program.Dir;
        status.AutoEllipsis = true;
        bar = new ProgressBar();
        bar.SetBounds(24, 280, 512, 10);
        bar.Style = ProgressBarStyle.Continuous;
        log = new TextBox();
        log.Multiline = true;
        log.ReadOnly = true;
        log.ScrollBars = ScrollBars.Vertical;
        log.Font = new Font("Consolas", 8.5f);
        log.BackColor = Color.White;
        log.SetBounds(24, 298, 512, 110);

        go = new Button();
        go.Text = upgrade ? "Update" : "Install";
        go.SetBounds(346, 420, 92, 30);
        go.Click += delegate { Start(); };
        close = new Button();
        close.Text = "Cancel";
        close.SetBounds(444, 420, 92, 30);
        close.Click += delegate { Close(); };
        AcceptButton = go;
        Controls.AddRange(new Control[] { title, sub, what, desktop, autostart, removeOld, privacy, status, bar, log, go, close });
        FormClosing += delegate(object o, FormClosingEventArgs e) { if (busy) e.Cancel = true; };
    }

    CheckBox Box(string text, int y, bool on)
    {
        CheckBox c = new CheckBox();
        c.Text = text;
        c.Checked = on;
        c.SetBounds(26, y, 510, 22);
        return c;
    }

    void Say(string s)
    {
        if (IsDisposed) return;
        BeginInvoke((MethodInvoker)delegate
        {
            log.AppendText(s + Environment.NewLine);
            status.Text = s.StartsWith(">") ? s.TrimStart('>', ' ') : s;
        });
    }

    void Start()
    {
        if (done) { Close(); return; }
        busy = true;
        go.Enabled = close.Enabled = desktop.Enabled = autostart.Enabled = removeOld.Enabled = false;
        bar.Style = ProgressBarStyle.Marquee;
        bool d = desktop.Checked, a = autostart.Checked, r = removeOld.Visible && removeOld.Checked;
        Thread t = new Thread(delegate()
        {
            int code;
            try { code = Installer.Run(Say, d, a, r); }
            catch (Exception e) { Say("Setup could not finish: " + e.Message); code = 1; }
            BeginInvoke((MethodInvoker)delegate
            {
                busy = false;
                done = true;
                bar.Style = ProgressBarStyle.Continuous;
                bar.Value = code == 0 ? 100 : 0;
                status.Text = code == 0 ? Program.Name + " is installed. It is running in the tray, by the clock." : "Setup did not finish. See the lines below.";
                close.Text = "Close";
                close.Enabled = true;
                go.Visible = false;
                AcceptButton = close;
            });
        });
        t.IsBackground = true;
        t.Start();
    }
}
