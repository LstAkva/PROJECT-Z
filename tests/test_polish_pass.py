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


def test_tool_pages_use_the_shared_brand_theme():
    for name, html in TOOLS.items():
        assert "js/zakowhat-tailwind-brand.js" in html, name
        assert "tailwind.config = {" not in html, name                     # no page-local indigo palette
        assert html.index("cdn.tailwindcss.com") < html.index("zakowhat-tailwind-brand.js"), name
        assert "Cinzel" not in html and "Playfair+Display" in html, name
        assert 'brand_mark("' in html, name                                 # the real mark, not a "Z" tile
    # indigo utilities now resolve to the brand burgundy, slate to the ink/charcoal neutrals
    assert '600: "#782F3B"' in BRAND_JS and 'indigo: burgundy' in BRAND_JS
    assert '900: "#171417"' in BRAND_JS and '800: "#30252B"' in BRAND_JS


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
