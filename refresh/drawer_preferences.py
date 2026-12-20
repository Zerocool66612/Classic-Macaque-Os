"""Pure geometry and persistence rules for desktop drawers."""
DEFAULT_FRACTION = (0.78, 0.72)
MAX_SAVED_DRAWERS = 120


def valid_drawer_size(value):
    if (isinstance(value, (tuple, list)) and len(value) == 2
            and all(type(n) is int and 1 <= n <= 16384 for n in value)):
        return tuple(value)
    return None


def preferred_drawer_size(width, height, fraction=DEFAULT_FRACTION):
    return max(280, round(width * fraction[0])), max(200, round(height * fraction[1]))


def fit_drawer_size(desired, width, height):
    # Keep the saved size independent of temporary screen/workspace sizes.
    return min(max(1, width), max(280, desired[0])), min(max(1, height), max(200, desired[1]))


def saved_drawer_entries(entries):
    result, seen = [], set()
    for item in entries:
        if not item:
            continue
        key = (item['kind'], item['value'], item['workspace'])
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result[:MAX_SAVED_DRAWERS]
