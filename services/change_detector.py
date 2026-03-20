RATING_THRESHOLD = 0.1


def detect_changes(prev: dict | None, curr: dict) -> list[dict]:
    if prev is None:
        return []

    changes = []
    for field in ("version", "whats_new", "description"):
        old_val = prev.get(field)
        new_val = curr.get(field)
        if old_val != new_val:
            changes.append({"field": field, "old_value": old_val, "new_value": new_val})

    old_rating = prev.get("rating")
    new_rating = curr.get("rating")
    if old_rating is None and new_rating is not None:
        changes.append({"field": "rating", "old_value": None, "new_value": str(new_rating)})
    elif old_rating is not None and new_rating is not None:
        if abs(new_rating - old_rating) > RATING_THRESHOLD:
            changes.append({"field": "rating", "old_value": str(old_rating), "new_value": str(new_rating)})

    return changes
