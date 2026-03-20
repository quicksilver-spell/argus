import pytest
from services.change_detector import detect_changes


def make_snapshot(**kwargs):
    base = {
        "version": "1.0.0",
        "whats_new": "초기 버전",
        "rating": 4.0,
        "description": "앱 설명",
    }
    base.update(kwargs)
    return base


def test_no_changes_when_identical():
    snap = make_snapshot()
    assert detect_changes(snap, snap.copy()) == []


def test_returns_empty_when_prev_is_none():
    assert detect_changes(None, make_snapshot()) == []


def test_version_change_detected():
    prev = make_snapshot(version="1.0.0")
    curr = make_snapshot(version="1.1.0")
    changes = detect_changes(prev, curr)
    assert len(changes) == 1
    assert changes[0]["field"] == "version"
    assert changes[0]["old_value"] == "1.0.0"
    assert changes[0]["new_value"] == "1.1.0"


def test_whats_new_change_detected():
    prev = make_snapshot(whats_new="버그 수정")
    curr = make_snapshot(whats_new="신규 기능 추가")
    changes = detect_changes(prev, curr)
    assert any(c["field"] == "whats_new" for c in changes)


def test_whats_new_none_to_text_detected():
    prev = make_snapshot(whats_new=None)
    curr = make_snapshot(whats_new="첫 업데이트 내용")
    changes = detect_changes(prev, curr)
    assert any(c["field"] == "whats_new" for c in changes)


def test_rating_change_above_threshold_detected():
    prev = make_snapshot(rating=4.0)
    curr = make_snapshot(rating=4.2)
    changes = detect_changes(prev, curr)
    assert any(c["field"] == "rating" for c in changes)


def test_rating_change_below_threshold_ignored():
    prev = make_snapshot(rating=4.0)
    curr = make_snapshot(rating=4.05)
    changes = detect_changes(prev, curr)
    assert not any(c["field"] == "rating" for c in changes)


def test_description_change_detected():
    prev = make_snapshot(description="기존 설명")
    curr = make_snapshot(description="새로운 설명")
    changes = detect_changes(prev, curr)
    assert any(c["field"] == "description" for c in changes)


def test_multiple_changes_returned():
    prev = make_snapshot(version="1.0.0", whats_new="버그 수정")
    curr = make_snapshot(version="2.0.0", whats_new="대규모 업데이트")
    changes = detect_changes(prev, curr)
    fields = {c["field"] for c in changes}
    assert "version" in fields
    assert "whats_new" in fields


def test_rating_none_handled_gracefully():
    prev = make_snapshot(rating=None)
    curr = make_snapshot(rating=4.5)
    changes = detect_changes(prev, curr)
    assert any(c["field"] == "rating" for c in changes)
