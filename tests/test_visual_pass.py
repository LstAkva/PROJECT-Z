"""
Visual pass, Dec 2026:
1. Arena on phones: topics in one swipeable row, so packs start on the first screen (the page never scrolls sideways);
2. homepage: real catalogue numbers under the hero, shorter game cards;
3. Arena cards: a line icon and accent per topic, a progress bar for started / finished packs;
4. game feel: a ring around the clock, verdict pop / shake, results count up and confetti — all optional motion.
"""
import re
from pathlib import Path

import pytest

from services import catalog_stats
from tests.test_player_progress import make_classic_pack

CSS = Path("static/css/zakowhat-design-system.css").read_text(encoding="utf-8")
MOTION = Path("static/js/zakowhat-motion.js").read_text(encoding="utf-8")


def _section_25():
    return CSS[CSS.index("25. VISUAL PASS"):]


@pytest.fixture(autouse=True)
def fresh_stats():
    catalog_stats.clear_cache()
    yield
    catalog_stats.clear_cache()


# --- 2. homepage numbers ------------------------------------------------------------------------------------------

def test_homepage_shows_real_pack_and_question_counts(client, db_session):
    assert 'id="home-stats"' not in client.get("/").text          # nothing published: no strip, no made-up numbers
    catalog_stats.clear_cache()
    make_classic_pack(db_session, "Birinchi")
    make_classic_pack(db_session, "Ikkinchi")
    stats = catalog_stats.catalog_stats(db_session)
    html = client.get("/").text
    strip = html[html.index('id="home-stats"'):html.index("</ul>", html.index('id="home-stats"'))]
    assert f"<strong>{stats['packs']}</strong>" in strip and f"<strong>{stats['questions']}</strong>" in strip
    from tests.test_player_progress import CLASSIC_Q
    assert stats["packs"] == 2 and stats["questions"] == 2 * CLASSIC_Q


def test_unlisted_packs_are_not_counted(db_session):
    from models import QuizVersion
    pack = make_classic_pack(db_session, "Yashirin")
    version = db_session.query(QuizVersion).filter_by(quiz_id=pack.id).one()
    version.published_manifest = {**(version.published_manifest or {}), "visibility": "unlisted"}
    db_session.commit()
    assert catalog_stats.catalog_stats(db_session)["packs"] == 0


def test_homepage_still_renders_when_counting_fails(client, monkeypatch):
    import main
    monkeypatch.setattr(main, "catalog_stats", lambda db: 1 / 0)
    res = client.get("/")
    assert res.status_code == 200 and 'id="home-stats"' not in res.text


def test_game_cards_are_short_facts(client):
    html = client.get("/").text
    card = html[html.index('id="game-card-zakovat"'):html.index('id="game-card-svoyak"')]
    assert card.count("<li>") == 3 and "mavjud bo‘lsa izoh" in card


# --- 1. Arena on phones --------------------------------------------------------------------------------------------

def test_phone_topics_swipe_inside_their_row_only():
    phone = _section_25()[_section_25().index("Arena on phones"):]
    phone = phone[:phone.index("Game: a ring")]
    assert "#arena-category-pills" in phone and "flex-wrap: nowrap" in phone and "overflow-x: auto" in phone
    assert "min-width: 0" in phone                                  # the row cannot widen the page
    assert ".arena-catalog-desc" in phone and "display: none" in phone
    old = CSS[CSS.index("Responsive Mobile Arena Mode"):CSS.index("COOKIE CONSENT FIRST-VISIT BANNER")]
    assert "#arena-category-pills" not in old                     # the old forced wrap is gone


def test_active_topic_is_scrolled_into_view(client):
    html = client.get("/arena").text
    assert "pillsContainer.scrollWidth > pillsContainer.clientWidth" in html


# --- 3. topic cards -----------------------------------------------------------------------------------------------

def test_every_topic_has_an_icon_and_an_accent_in_both_themes(client):
    html = client.get("/arena").text
    icons = html[html.index("const PACK_TOPIC_ICONS"):]
    for topic in ("tarix", "adabiyot", "geografiya", "fan", "sanat", "mantiq", "madaniyat", "milliy"):
        assert f"{topic}: PACK_TOPIC_SVG(" in icons, topic
        assert f'.pack-topic[data-topic="{topic}"]' in CSS, topic
        assert len(re.findall(rf"--topic-{topic}: #[0-9A-F]{{6}};", CSS)) == 2, topic   # dark and light
    assert "other: PACK_TOPIC_SVG(" in icons


def test_progress_bar_uses_only_the_players_own_progress(client):
    html = client.get("/arena").text
    fn = html[html.index("function paintPackBar(card, p)"):]
    fn = fn[:fn.index("// Generic labels repeat")]
    assert "fetch(" not in fn and "p.state === 'in_progress'" in fn and "p.best.correct" in fn
    assert 'data-total="${Number(specQuestions)' in html


# --- 4. game feel -------------------------------------------------------------------------------------------------

def test_clock_ring_follows_the_real_countdown(client):
    html = client.get("/arena").text
    timer = html[html.index("function startTimer(seconds)"):html.index("function handleTimeOut()")]
    assert "classList.toggle('has-ring', !untimed && full > 0)" in timer and "--clock-frac" in timer
    assert "state.clockFull = Number(question.time_limit_seconds) || 0;" in html
    assert "conic-gradient(currentColor calc(var(--clock-frac, 1) * 360deg)" in CSS


def test_results_celebration_is_optional_and_never_changes_numbers(client):
    html = client.get("/arena").text
    assert html.count("data-count-up") == 3
    assert "if (window.zwCelebrateResults)" in html
    # defined only after the reduced-motion early return, so reduced motion shows the numbers untouched
    assert MOTION.index("if (reduce ||") < MOTION.index("window.zwCelebrateResults")
    assert "else el.textContent = String(target);" in MOTION


def test_new_motion_stops_under_reduced_motion():
    reduced = _section_25()[_section_25().rindex("@media (prefers-reduced-motion: reduce)"):]
    for selector in (".game-clock.has-ring.is-low", ".feedback-banner.correct", ".feedback-banner.incorrect",
                     ".zw-confetti"):
        assert selector in reduced, selector


def test_section_25_uses_theme_tokens_only():
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", _section_25())
