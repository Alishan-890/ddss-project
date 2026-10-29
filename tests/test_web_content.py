from pathlib import Path


WEB_DIR = Path(__file__).resolve().parents[1] / "web"


def test_public_form_uses_correct_description_and_schedule_wording():
    app = (WEB_DIR / "app.js").read_text(encoding="utf-8")

    assert "Join the organizing committee as a volunteer guide, usher, or lab mentor." not in app
    assert "Schedule: ${esc(displayDateTime(form.open_time, \"Immediately\"))} to" in app
    assert 'json("/api/public/forms", { cache: "no-store" })' in app


def test_sidebar_labels_and_wrapping_rules_are_present():
    app = (WEB_DIR / "app.js").read_text(encoding="utf-8")
    styles = (WEB_DIR / "styles.css").read_text(encoding="utf-8")

    for label in ("Public Portal Mode", "Student Registration", "Cabinet & Admin Login"):
        assert label in app
    assert ".nav-button { width: 100%; min-width: 0;" in styles
    assert "white-space: normal;" in styles
