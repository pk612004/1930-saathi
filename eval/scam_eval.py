"""Accuracy of the scam-type classifier on the labelled samples.

    python -m eval.scam_eval
"""
from __future__ import annotations

from collections import Counter

from saathi.classifier import SCAM_TYPES, classify_text

from .scam_samples import HELDOUT, KNOWN_FAILURES, SAMPLES

TYPES = list(SCAM_TYPES) + ["other"]


def evaluate(samples=SAMPLES):
    rows = []
    for expected, text in samples:
        r = classify_text(text)
        rows.append((expected, r, text))
    correct = sum(1 for e, r, _ in rows if r.scam_type == e)
    return correct, len(rows), rows


def report() -> str:
    correct, n, rows = evaluate()
    lines = [f"Scam-type accuracy: {correct}/{n} = {correct / n:.1%}", ""]
    per = Counter(e for e, _, _ in rows)
    ok = Counter(e for e, r, _ in rows if r.scam_type == e)
    for t in TYPES:
        if per[t]:
            lines.append(f"  {t:20s} {ok[t]}/{per[t]}")
    review = [r for _, r, _ in rows if r.needs_review]
    wrong_flagged = sum(1 for e, r, _ in rows if r.scam_type != e and r.needs_review)
    wrong = n - correct
    lines += ["", f"Marked 'needs officer review': {len(review)}/{n}"
                  f" (wrong answers caught by review flag: {wrong_flagged}/{wrong})", ""]
    for e, r, text in rows:
        mark = "OK  " if r.scam_type == e else "MISS"
        lines.append(f"{mark} exp={e:18s} got={r.scam_type:18s} conf={r.confidence:.2f}"
                     f"{' REVIEW' if r.needs_review else ''}  | {text[:70]}")
    hc, hn, hrows = evaluate(HELDOUT)
    hwrong = [(e, r) for e, r, _ in hrows if r.scam_type != e]
    lines += ["", f"Held-out set (written after the classifier, not tuned on): {hc}/{hn} = {hc / hn:.1%}",
              f"  wrong answers caught by review flag: {sum(r.needs_review for _, r in hwrong)}/{len(hwrong)}"]
    for e, r, text in hrows:
        mark = "OK  " if r.scam_type == e else "MISS"
        lines.append(f"{mark} exp={e:18s} got={r.scam_type:18s} conf={r.confidence:.2f}"
                     f"{' REVIEW' if r.needs_review else ''}  | {text[:70]}")
    lines += ["", "Known failure cases:"]
    for e, text, why in KNOWN_FAILURES:
        r = classify_text(text)
        lines.append(f"  exp={e} got={r.scam_type} conf={r.confidence:.2f}"
                     f"{' REVIEW' if r.needs_review else ''} | {text}")
        lines.append(f"    reason given: {r.reason}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(report())
