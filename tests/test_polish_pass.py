"""
Final polish pass, Dec 2026:
1. the creator / owner tools (Question Bank, Builder, Owner panel) use the brand theme instead of indigo/slate SaaS colours,
   the real brand mark, and headers that wrap on phones instead of pushing the page sideways;
2. the Question Bank header shows real counts, not fixed numbers;
3. the shared sign-in window is parchment in the light theme (like the Arena's), not white + slate;
4. header theme icons use the palette; footer links are proper tap targets on phones.
"""
import re
from pathlib import Path

CSS = Path("static/css/zakowhat-design-system.css").read_text(encoding="utf-8")
BRAND_JS = Path("static/js/zakowhat-tailwind-brand.js").read_text(encoding="utf-8")
TOOLS = {name: Path(f"templates/{name}.html").read_text(encoding="utf-8") for name in ("bank", "builder", "owner")}
AUTH_MODAL = Path("templates/components/auth_modal.html").read_text(encoding="utf-8")


TOOLS_CSS = Path("static/css/tailwind-tools.css").read_text(encoding="utf-8")


def test_tool_pages_use_the_shared_brand_theme():
    for name, html in TOOLS.items():
        assert "css/tailwind-tools.css" in html, name
        assert "tailwind.config = {" not in html, name                     # no page-local indigo palette
        assert "Cinzel" not in html and "Playfair+Display" in html, name
        assert 'brand_mark("' in html, name                                 # the real mark, not a "Z" tile
    # the config the stylesheet was generated with: indigo -> brand burgundy, slate -> ink/charcoal neutrals
    assert '600: "#782F3B"' in BRAND_JS and 'indigo: burgundy' in BRAND_JS
    assert '900: "#171417"' in BRAND_JS and '800: "#30252B"' in BRAND_JS


def test_tool_pages_do_not_run_tailwind_in_the_browser():
    """Faster tool pages: a prebuilt stylesheet instead of downloading and running the Tailwind Play CDN."""
    for name, html in TOOLS.items():
        assert "cdn.tailwindcss.com" not in html, name
        assert "zakowhat-tailwind-brand.js" not in html, name               # build-time config only
    # generated with the brand theme: burgundy buttons, ink page, brand radius
    assert ".bg-indigo-600{--tw-bg-opacity:1;background-color:rgb(120 47 59" in TOOLS_CSS
    assert ".bg-slate-950{--tw-bg-opacity:1;background-color:rgb(16 14 16" in TOOLS_CSS
    assert ".rounded-xl{border-radius:8px}" in TOOLS_CSS


def test_tool_stylesheet_covers_every_utility_the_tool_pages_use():
    """Every simple utility class in the tool templates has a rule in the prebuilt stylesheet."""
    import re
    simple = re.compile(r"^-?(bg|text|border|rounded|p[trblxy]?|m[trblxy]?|gap|w|h|min-h|max-w|flex|grid|items|justify|"
                        r"font|tracking|leading|shadow|opacity|space-[xy]|divide|ring|inset|top|left|right|bottom|z)(-[a-z0-9./]+)*$")
    missing = set()
    for name, html in TOOLS.items():
        for attr in re.findall(r'class="([^"$`{}]*)"', html):
            for cls in attr.split():
                if simple.match(cls) and f".{re.escape(cls).replace('/', chr(92) + '/')}" not in TOOLS_CSS \
                        and "." + cls.replace("/", "\\/").replace(".", "\\.") not in TOOLS_CSS:
                    missing.add(cls)
    known_non_tailwind = {"text-xxs"}                                   # page-defined or no-op names, if any
    assert missing - known_non_tailwind == set(), sorted(missing)[:20]


def test_tool_headers_wrap_instead_of_overflowing_on_phones():
    for name, html in TOOLS.items():
        header = html[html.index("<header"):html.index("</header>")]
        assert "flex-wrap" in header and "h-16 flex items-center justify-between" not in header, name


def test_icon_only_builder_buttons_keep_a_name_on_phones():
    html = TOOLS["builder"]
    for label in ("Ko'rish", "Qoralamalar", "Yangi Kviz"):
        assert f'aria-label="{label}"' in html, label


def test_question_bank_header_counts_are_real():
    html = TOOLS["bank"]
    assert "3,284" not in html and "3,259" not in html
    fn = html[html.index("async function loadBankStats()"):html.index("function initEventListeners()")]
    assert "loadBankStats();" in html and "status=${status}&page_size=1" in fn and "'ready'" in fn and "'needs_review'" in fn


def test_question_bank_counts_match_the_api(client, db_session, monkeypatch):
    """The two count-only requests the header makes return the bank's own totals."""
    from models import Question
    from tests.test_player_progress import _hdr, _user
    owner = _user(db_session, "polish-owner@zakowhat.test", "Polish Owner")
    monkeypatch.setenv("OWNER_EMAIL", owner.email)
    for i, st in enumerate(("ready", "ready", "needs_review", "draft")):
        db_session.add(Question(text=f"Polish savol {i}", status=st, category="Tarix"))
    db_session.commit()
    counts = {s: client.get(f"/api/questions?status={s}&page_size=1", headers=_hdr(owner)).json()["total"]
              for s in ("ready", "needs_review")}
    assert counts == {"ready": 2, "needs_review": 1}


def test_shared_sign_in_window_is_parchment_in_light_theme():
    light = "\n".join(re.findall(r'\[data-theme="light"\][^{]*\{[^}]*\}', AUTH_MODAL))
    assert "#FFFFFF" not in light and "#0f172a" not in light and "#475569" not in light and "#f8fafc" not in light
    assert "var(--bg-surface" in light and "var(--text-main" in light


def test_theme_icons_use_the_palette():
    start = CSS.index(".sun-icon,")
    block = CSS[start:CSS.index("}", start)]
    assert "color: inherit" in block and not re.search(r"#[0-9a-fA-F]{6}", block)
    assert ".moon-icon {\n  color: #60A5FA" not in CSS                     # the sky-blue moon is gone


def test_footer_links_are_tap_targets_on_phones():
    rule = CSS[CSS.index("Phones: footer links"):CSS.index("Reduced motion: no ring pulse")]
    assert ".footer-link" in rule and ".room-small-btn" in rule and "min-height: 36px" in rule
