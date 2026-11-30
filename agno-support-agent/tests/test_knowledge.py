"""The reference material the attendant answers from."""

from __future__ import annotations

import pathlib

import pytest

from support_agent import knowledge
from support_agent.knowledge import KNOWLEDGE_DIR, knowledge_documents, load_knowledge


def test_the_knowledge_directory_ships_with_the_example() -> None:
    """A clone with no reference material produces an attendant that invents answers."""
    assert KNOWLEDGE_DIR.is_dir()
    assert knowledge_documents(), "no markdown in knowledge/"


def test_it_loads_and_carries_the_substance() -> None:
    text = load_knowledge()
    for topic in ("quota", "webhook", "number_alias", "connected"):
        assert topic in text, f"reference material never mentions {topic!r}"


def test_it_covers_the_topics_this_attendant_gets_asked_about() -> None:
    """These are real questions a customer asks, not incidental substrings.

    Each one failing here means the attendant would answer from nothing and
    either invent a figure or wrongly claim not to know, on exactly the
    topics most likely to cost a customer real money if gotten wrong.
    """
    text = load_knowledge()
    for topic in (
        "mark_as_read",
        "Transcrição",
        "not_configured",
        "retention",
        "typing indicator",
        "resell",
        "dashboard.turbonotify.com",
    ):
        assert topic in text, f"reference material never mentions {topic!r}"


def test_it_teaches_the_current_retention_and_pairing_facts() -> None:
    """Both were wrong once, and the attendant repeats whatever it reads.

    Content is retained for hours (4 by default on the free plan, 24 on the paid
    ones, up to 72), and an expired message is still returned with
    ``content_expired``, not "not found". A partner's customer can link a number
    with a pairing code or a QR code.
    """
    text = " ".join(load_knowledge().split())
    assert "content_expired" in text
    assert "Gratuito keeps 4 hours by default (or 1)" in text
    assert "Lobo Solitário keeps 24 by default and lets the customer choose 1, 4, 7, 12 or 24" in text
    assert "Setting storage up is part of the paid plans" in text
    assert "1, 4, 7, 12, 24 or 72 hours" in text
    assert "starts at 1 hour" not in text
    assert "3 fixed days" not in text
    assert "QR code" in text
    # Disconnecting does not stop billing; only removing does.
    assert "billed every cycle until it is removed" in text
    # A scheduled removal is a date, not a status, and the number keeps working.
    assert "pending_deletion" not in text
    assert "keeps working until its" in text


def test_the_order_is_stable(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An unstable prefix invalidates prompt caching on every single run.

    Asserted against a corpus this test OWNS, because the shipped one holds a
    single file and every ordering assertion over one item is vacuous. The
    previous two versions were both tautologies: `load_knowledge` is cached, so
    calling it twice compares an object with itself, and `knowledge_documents()`
    already returns `sorted(...)`, so comparing it to its own sort cannot
    differ. Reversing the real load order left the whole file green.

    Written out of alphabetical order on purpose, so a loader that used
    directory order rather than sorting would fail here.
    """
    (tmp_path / "b-second.md").write_text("second document\n", encoding="utf-8")
    (tmp_path / "a-first.md").write_text("first document\n", encoding="utf-8")
    monkeypatch.setattr(knowledge, "KNOWLEDGE_DIR", tmp_path)
    load_knowledge.cache_clear()

    text = load_knowledge()
    assert text.index("a-first.md") < text.index("b-second.md"), (
        "documents are composed out of filename order, so the prompt prefix "
        "changes between runs and prompt caching never hits"
    )

    load_knowledge.cache_clear()
    assert load_knowledge() == text

    load_knowledge.cache_clear()
