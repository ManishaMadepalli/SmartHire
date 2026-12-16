"""SmartHire real-website background.
Put this file next to app.py and run:  python apply_background.py
(or: python apply_background.py your_file.py)
It makes a backup, patches the CSS, checks the result compiles, then saves."""
import shutil
import sys
from pathlib import Path

MARKER = "/* Real-website background */"

OLD_APP = ".stApp {background:linear-gradient(135deg,#eef4ff,#f8f9ff 50%,#f3efff);color:#172033}"
OLD_HEADER = 'header[data-testid="stHeader"] {background:transparent}'
OLD_BLOCK = ".block-container {padding-top:3.5rem;max-width:1300px}"

NEW_CSS = MARKER + '''
.stApp {
    color:#172033;
    background:
        radial-gradient(900px 500px at 10% -5%, rgba(99,102,241,.22), transparent 60%),
        radial-gradient(800px 500px at 95% 5%, rgba(168,85,247,.18), transparent 60%),
        radial-gradient(900px 600px at 50% 110%, rgba(56,189,248,.16), transparent 60%),
        linear-gradient(180deg,#f8faff,#eef2ff);
    background-attachment:fixed;
}
/* faint dot-grid texture */
.stApp::before {
    content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
    background-image:radial-gradient(rgba(79,70,229,.10) 1px, transparent 1px);
    background-size:24px 24px;
    mask-image:linear-gradient(180deg,#000 0%,transparent 70%);
    -webkit-mask-image:linear-gradient(180deg,#000 0%,transparent 70%);
}
/* top bar like a website navbar */
header[data-testid="stHeader"] {
    background:rgba(255,255,255,.7) !important;
    backdrop-filter:blur(10px);
    border-bottom:1px solid #e0e7ff;
}
/* white content panel, like a real site's main section */
.block-container {
    position:relative;z-index:1;
    background:rgba(255,255,255,.72);
    backdrop-filter:blur(10px);
    border:1px solid rgba(224,231,255,.9);
    border-radius:24px;
    box-shadow:0 20px 50px rgba(30,41,99,.08);
    margin-top:1.2rem;margin-bottom:1.2rem;
    padding:2.5rem 2.5rem 2rem !important;
    max-width:1300px;
}'''

OLD_FOOTER = ("<div style='text-align:center;color:#64748b;padding:10px'>")
NEW_FOOTER = ("<div style='text-align:center;color:#64748b;padding:18px;"
              "margin-top:20px;border-top:1px solid #e0e7ff'>")


def find_app():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    for path in [here / "app.py", *sorted(here.glob("*.py"))]:
        if path.exists() and path.name != Path(__file__).name and "backup" not in path.stem:
            if 'page_title="SmartHire"' in path.read_text(encoding="utf-8-sig"):
                return path
    sys.exit("App file not found. Run: python apply_background.py your_file.py")


def main():
    app = find_app().resolve()
    code = app.read_text(encoding="utf-8-sig")
    if MARKER in code:
        sys.exit("Background already applied. Run: streamlit run " + app.name)

    for old in (OLD_APP, OLD_HEADER, OLD_BLOCK):
        if old not in code:
            sys.exit("Expected CSS line not found, nothing changed:\n" + old)

    code = code.replace(OLD_APP, NEW_CSS, 1)
    code = code.replace(OLD_HEADER + "\n", "", 1)
    code = code.replace(OLD_BLOCK + "\n", "", 1)
    code = code.replace(OLD_FOOTER, NEW_FOOTER, 1)

    compile(code, str(app), "exec")  # stop here if anything is broken

    backup = app.with_name(app.stem + "_before_background.py")
    if not backup.exists():
        shutil.copy(app, backup)
    app.write_text(code, encoding="utf-8")
    print(f"Done. Old version saved as {backup.name}")
    print(f"Now run: streamlit run {app.name}")


if __name__ == "__main__":
    main()
