"""SmartHire UI upgrade. Keep this file next to app.py and run:  python upgrade_ui.py
It restyles every page and leaves your questions, database and logic unchanged."""
import re
import shutil
import sys
from pathlib import Path

MARKER = "# --- SMARTHIRE UI V2 ---"

STYLE = MARKER + '''
# Always use the light theme, even when the computer is in dark mode
if st.get_option("theme.base") != "light":
    for _key, _value in {"base": "light", "primaryColor": "#4f46e5", "backgroundColor": "#f5f7ff",
                         "secondaryBackgroundColor": "#ffffff", "textColor": "#172033"}.items():
        st._config.set_option("theme." + _key, _value)
    st.rerun()

st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#eef4ff,#f8f9ff 50%,#f3efff);color:#172033}
header[data-testid="stHeader"] {background:transparent}
.block-container {padding-top:3.5rem;max-width:1300px}
h1,h2,h3 {color:#172554;letter-spacing:-.3px}

/* Sidebar */
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#0f172a,#1e1b4b 55%,#312e81)}
section[data-testid="stSidebar"] * {color:#fff}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    width:100%;padding:9px 12px;margin:3px 0;border-radius:10px;
    background:rgba(255,255,255,.06);transition:.2s}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background:rgba(255,255,255,.16);transform:translateX(4px)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);box-shadow:0 6px 16px rgba(124,58,237,.4)}
section[data-testid="stSidebar"] input {
    background:#fff !important;color:#172033 !important;-webkit-text-fill-color:#172033 !important}
section[data-testid="stSidebar"] details,
section[data-testid="stSidebar"] summary {background:transparent !important}
section[data-testid="stSidebar"] button {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);border:0}
section[data-testid="stSidebar"] div[data-testid="stAlert"] > div {background:rgba(34,197,94,.22)}

section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(div[role="radiogroup"]),
section[data-testid="stSidebar"] div[data-testid="stRadio"],
section[data-testid="stSidebar"] div[role="radiogroup"] {width:100% !important}

/* Page banner */
.hero {padding:28px 32px;border-radius:20px;margin-bottom:22px;
    background:linear-gradient(115deg,#172554,#3730a3 55%,#7c3aed);
    box-shadow:0 14px 32px rgba(55,48,163,.25);animation:rise .5s ease}
.hero h1 {color:#fff !important;margin:0;padding:0;font-size:2.2rem}
.hero p {color:#e0e7ff;margin:8px 0 0;font-size:1.05rem}
@keyframes rise {from {opacity:0;transform:translateY(12px)} to {opacity:1;transform:none}}

/* Cards */
div[data-testid="stMetric"], div[data-testid="stForm"], div[data-testid="stExpander"] details {
    background:#fff;border:1px solid #e0e7ff;border-radius:16px;
    box-shadow:0 6px 18px rgba(30,41,99,.07)}
div[data-testid="stMetric"] {padding:18px;border-top:4px solid #6366f1;transition:.2s}
div[data-testid="stMetric"]:hover {transform:translateY(-4px);box-shadow:0 12px 26px rgba(79,70,229,.18)}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] label p {color:#475569 !important}
div[data-testid="stMetricValue"] {color:#312e81 !important;font-weight:800}
div[data-testid="stForm"] {padding:24px}
.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin:8px 0 18px}
.card {background:#fff;border:1px solid #e0e7ff;border-radius:16px;padding:20px;
    box-shadow:0 6px 18px rgba(30,41,99,.07);transition:.2s}
.card:hover {transform:translateY(-5px);box-shadow:0 14px 28px rgba(79,70,229,.18)}
.card .icon {font-size:2rem}
.card b {display:block;margin:8px 0 4px;color:#172554;font-size:1.05rem}
.card span {color:#64748b;font-size:.92rem}

/* Buttons, progress, tables, inputs */
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    background:linear-gradient(90deg,#4f46e5,#7c3aed);color:#fff;border:0;border-radius:10px;
    padding:.55rem 1.3rem;font-weight:600;box-shadow:0 6px 14px rgba(99,102,241,.3);transition:.2s}
.stButton button:hover, .stFormSubmitButton button:hover, .stDownloadButton button:hover {
    color:#fff;transform:translateY(-2px);filter:brightness(1.1)}
.stButton button p, .stFormSubmitButton button p, .stDownloadButton button p {color:#fff}
div[data-testid="stProgress"] div[role="progressbar"] > div > div {
    background:linear-gradient(90deg,#4f46e5,#a855f7)}
div[data-testid="stDataFrame"] {border-radius:14px;overflow:hidden;box-shadow:0 6px 18px rgba(30,41,99,.08)}
div[data-testid="stAlert"] {border-radius:12px}
div[data-baseweb="select"] > div, div[data-baseweb="input"] {border-radius:10px}
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


'''

DASHBOARD = '''if page == "Dashboard":
    hero("Welcome to SmartHire 🎓", "Your student employability and career-preparation workspace.")
    students, assessments, tasks, completed = get_dashboard_stats()
    a, b, c, d = st.columns(4)
    a.metric("👥 Registered Students", students)
    b.metric("📝 Saved Assessments", assessments)
    c.metric("📚 Learning Tasks", tasks)
    d.metric("✅ Tasks Completed", completed)
    p = profile_now()
    if p:
        st.subheader(f"Welcome back, {p.get('display_name','Student')}!")
        st.write(f"**Career interest:** {p.get('career_interest') or 'Not specified'}  |  **Degree:** {p.get('degree') or 'Not specified'}")
        tasks_df = pd.DataFrame(get_learning_tasks(p["student_id"]))
        if not tasks_df.empty:
            st.subheader("Your current learning tasks")
            st.dataframe(tasks_df[["skill","task_title","status","due_date"]], use_container_width=True, hide_index=True)
    else:
        st.info("👉 Start by saving your details in **My Profile**.")
    st.subheader("Your journey")
    steps = [("👤", "1. Build profile", "Save your details and rate your skills."),
             ("🎯", "2. Find skill gaps", "Compare your skills with a career role."),
             ("📚", "3. Plan learning", "Create tasks from your gaps."),
             ("📈", "4. Track progress", "Update tasks and watch yourself improve.")]
    st.markdown('<div class="cards">' + "".join(
        f'<div class="card"><div class="icon">{i}</div><b>{t}</b><span>{s}</span></div>'
        for i, t, s in steps) + '</div>', unsafe_allow_html=True)
    st.caption("Any readiness score shown in SmartHire is a transparent profile-based indicator, not a guarantee of employment.")

'''

HEROES = {
    "👤 My Profile": "Tell us your goal and rate your current skills.",
    "📝 Employability Practice & Diagnostic Centre": "Practise aptitude, reasoning and technical questions with explanations.",
    "🎯 Skill Gap Analysis": "See what your target role needs and where to improve.",
    "🧭 Career Path Finder": "Discover the roles that best match your skills.",
    "🎓 Personalized Learning Resources": "Videos and websites matched to your role, skill and language.",
    "📚 My Action Plan": "Turn your skill gaps into clear next steps.",
    "📈 Progress Tracker": "Watch your learning move forward, one task at a time.",
}

THEME = '''[theme]
base = "light"
primaryColor = "#4f46e5"
backgroundColor = "#f5f7ff"
secondaryBackgroundColor = "#ffffff"
textColor = "#172033"
'''


def find_app():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    for path in [here / "app.py", *sorted(here.glob("*.py"))]:
        if path.exists() and path.name != Path(__file__).name and "backup" not in path.stem:
            if 'page_title="SmartHire"' in path.read_text(encoding="utf-8-sig"):
                return path
    sys.exit("App file not found. Run: python upgrade_ui.py your_file.py")


def main():
    app = find_app().resolve()
    code = app.read_text(encoding="utf-8-sig")
    if MARKER in code:
        sys.exit("The new design is already applied. Now run: streamlit run " + app.name)

    # 1. New global style
    code, n1 = re.subn(r'st\.markdown\("""\s*<style>.*?</style>\s*""",\s*unsafe_allow_html=True\)\s*',
                       lambda m: STYLE, code, count=1, flags=re.S)
    # 2. New dashboard
    code, n2 = re.subn(r'^if page == "Dashboard":.*?(?=^elif page == "My Profile":)',
                       lambda m: DASHBOARD, code, count=1, flags=re.S | re.M)
    if not (n1 and n2):
        sys.exit("Your file differs from the expected version. Nothing was changed.")

    # 3. Banner on every other page
    for title, subtitle in HEROES.items():
        old = f'st.title("{title}")'
        if old in code:
            code = code.replace(old, f'hero("{title}", "{subtitle}")')
        else:
            print("Skipped banner (title not found):", title)

    compile(code, str(app), "exec")  # stop here if anything is broken

    backup = app.with_name(app.stem + "_backup.py")
    if not backup.exists():
        shutil.copy(app, backup)
    app.write_text(code, encoding="utf-8")

    config = app.parent / ".streamlit" / "config.toml"
    config.parent.mkdir(exist_ok=True)
    if config.exists():
        shutil.copy(config, config.with_suffix(".toml.bak"))
    config.write_text(THEME, encoding="utf-8")

    print(f"Done. Old version saved as {backup.name}")
    print(f"Now run: streamlit run {app.name}")


if __name__ == "__main__":
    main()
