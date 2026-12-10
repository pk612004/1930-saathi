"""Scam-type classifier: accuracy on labelled transcripts, review flag, and wiring into cases and the console API."""
import json
import os
import tempfile

import pytest

from eval.scam_samples import HELDOUT, KNOWN_FAILURES, SAMPLES
from saathi.classifier import REVIEW_THRESHOLD, SCAM_TYPES, classify_case, classify_text
from saathi.demo import seed_cases
from saathi.models import Case, Turn
from saathi.store import Store


def _accuracy(samples):
    hits = [classify_text(t).scam_type == e for e, t in samples]
    return sum(hits), len(hits)


def test_every_type_has_samples():
    counts = {}
    for e, _ in SAMPLES:
        counts[e] = counts.get(e, 0) + 1
    for t in list(SCAM_TYPES) + ["other"]:
        assert 3 <= counts.get(t, 0) <= 4, t


@pytest.mark.parametrize("expected,text", SAMPLES, ids=[f"{e}-{i}" for i, (e, _) in enumerate(SAMPLES)])
def test_sample(expected, text):
    r = classify_text(text)
    assert r.scam_type == expected, r.reason


def test_accuracy_report(capsys):
    ok, n = _accuracy(SAMPLES)
    hok, hn = _accuracy(HELDOUT)
    with capsys.disabled():
        print(f"\n[scam classifier] labelled samples: {ok}/{n} = {ok / n:.1%}"
              f" | held-out (not tuned on): {hok}/{hn} = {hok / hn:.1%}")
    assert ok / n >= 0.9


def test_heldout_misses_are_flagged_for_review():
    """On unseen phrasing the classifier is often wrong; it must then at least say it is unsure."""
    for expected, text in HELDOUT:
        r = classify_text(text)
        if r.scam_type != expected:
            assert r.needs_review, (expected, text, r)


@pytest.mark.xfail(strict=True, reason="documented failure case (eval/scam_samples.py KNOWN_FAILURES)")
@pytest.mark.parametrize("expected,text,why", KNOWN_FAILURES, ids=[f"fail-{i}" for i in range(len(KNOWN_FAILURES))])
def test_known_failure(expected, text, why):
    assert classify_text(text).scam_type == expected


def test_no_cues_is_other_and_needs_review():
    r = classify_text("pata nahi, bas paise kat gaye")
    assert r.scam_type == "other" and r.confidence == 0 and r.needs_review
    assert r.reason


def test_single_weak_cue_needs_review():
    r = classify_text("ek link bheja tha")
    assert r.confidence < REVIEW_THRESHOLD and r.needs_review


def test_strong_clear_case_is_confident():
    r = classify_text("CBI officer ne video call pe bola digital arrest hai, parcel mein drugs mile")
    assert r.scam_type == "digital_arrest" and r.confidence >= 0.8 and not r.needs_review
    assert "cbi" in r.reason or "digital arrest" in r.reason


def test_payment_answers_do_not_create_a_type():
    # answers to the number questions must not be read as scam cues ("double five", app names, bank names)
    r = classify_text("double five . phonepe se . punjab national bank . haan . 45 hazaar")
    assert r.scam_type == "other"


def test_classify_case_uses_caller_turns_only():
    c = Case()
    c.transcript = [Turn("agent", "Kya aapne QR code scan kiya?", "t"), Turn("caller", "job ke registration fee ke naam pe", "t")]
    classify_case(c)
    assert c.scam_type == "job_task"


def test_demo_calls_get_scam_types():
    store = Store()
    ids = seed_cases(store)
    got = [store.cases[i].scam_type for i in ids]
    assert got == ["digital_arrest", "kyc_bank", "job_task", "kyc_bank", "upi_qr"]
    for i in ids:
        c = store.cases[i]
        assert c.scam_reason and 0 < c.scam_confidence <= 0.95


def test_queue_rows_and_filter():
    store = Store()
    seed_cases(store)
    rows = store.queue_view()
    assert all({"scam_type", "scam_label", "scam_confidence", "scam_reason", "scam_needs_review"} <= set(r) for r in rows)
    kyc = store.queue_view(scam_type="kyc_bank")
    assert len(kyc) == 2 and all(r["scam_type"] == "kyc_bank" for r in kyc)


def test_saved_and_reloaded_and_legacy_backfilled():
    path = os.path.join(tempfile.mkdtemp(), "t.db")
    s1 = Store(path)
    ids = seed_cases(s1)
    s1.save()
    # simulate a case saved before the classifier existed
    legacy = s1.cases[ids[0]].to_dict()
    for k in ("scam_type", "scam_label", "scam_confidence", "scam_reason", "scam_needs_review"):
        legacy.pop(k)
    s1.db.upsert_case(legacy)
    s1.db.conn.close()

    s2 = Store(path)
    assert s2.cases[ids[0]].scam_type == "digital_arrest"
    assert s2.cases[ids[2]].scam_type == "job_task"
    row = s2.db.one("SELECT data FROM cases WHERE id=?", (ids[0],))
    assert json.loads(row["data"])["scam_type"] == "digital_arrest"


def test_console_api_returns_and_filters_scam_type():
    from saathi.providers.gnani import MockSTT, MockTTS
    from saathi.providers.llm import NoLLM
    from saathi.server import App

    from .test_server import req, start_app

    app = App(store=Store(), stt=MockSTT(), tts=MockTTS(), llm=NoLLM())
    httpd, port = start_app(app)
    try:
        assert req(port, "POST", "/api/login", {"username": "admin", "password": app.first_password})[0] == 200
        assert req(port, "POST", "/api/demo/seed", {})[0] == 200
        st, q = req(port, "GET", "/api/queue")
        assert st == 200 and {r["scam_type"] for r in q["queue"]} >= {"digital_arrest", "kyc_bank", "upi_qr"}
        st, q = req(port, "GET", "/api/queue?scam_type=upi_qr")
        assert st == 200 and len(q["queue"]) == 1 and q["queue"][0]["scam_label"] == "UPI / QR scam"
        st, d = req(port, "GET", "/api/cases/" + q["queue"][0]["id"])
        assert d["scam_type"] == "upi_qr" and d["scam_reason"]
    finally:
        httpd.shutdown()
