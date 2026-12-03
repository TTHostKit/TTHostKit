// TTHostKit.exe, the program the Microsoft Store package starts. It hands over to the package's own Python:
//     python\pythonw.exe -s -X utf8 launch.pyw <the same arguments>
// and ends. Compiled by scripts/build_msix.py with the C# compiler that ships with Windows (.NET Framework 4).
using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Windows.Forms;

static class Launcher
{
    static string Quote(string a)
    {
        if (a.Length > 0 && a.IndexOfAny(new[] { ' ', '\t', '"' }) < 0) return a;
        string q = a.Replace("\"", "\\\"");
        if (q.EndsWith("\\")) q += "\\";  // a closing quote after a backslash would be read as a literal quote
        return "\"" + q + "\"";
    }

    [STAThread]
    static int Main(string[] args)
    {
        string dir = AppDomain.CurrentDomain.BaseDirectory;
        string pyw = Path.Combine(dir, "python", "pythonw.exe");
        string launcher = Path.Combine(dir, "launch.pyw");
        if (!File.Exists(pyw) || !File.Exists(launcher))
        {
            MessageBox.Show("TT HostKit is missing some of its files. Reinstall it from the Microsoft Store.", "TT HostKit",
                            MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
        StringBuilder a = new StringBuilder("-s -X utf8 " + Quote(launcher));  // -s: never load the PC's own Python packages
        foreach (string s in args) a.Append(' ').Append(Quote(s));
        ProcessStartInfo psi = new ProcessStartInfo(pyw, a.ToString());
        psi.UseShellExecute = false;
        psi.WorkingDirectory = dir;
        Process.Start(psi);
        return 0;
    }
}
