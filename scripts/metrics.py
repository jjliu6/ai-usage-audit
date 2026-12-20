"""Auditable counts for a hand-coded task ledger. No inference from raw text."""
from collections import Counter
from datetime import date
from math import isfinite

MODES = ("L1", "L2", "L3", "L4")
STAGES = ("frame", "steer", "check", "decide")
CHOICES = {
    "brief": ("ask", "co", "delegate", "act", "?"),
    "mode": (*MODES, "?"),
    "correction": ("yes", "no", "?"),
    "iteration": ("advance", "repair", "mixed", "none", "?"),
    "review": ("accepted", "rejected", "pending", "na", "?"),
    "outcome": ("verified", "reported", "failed", "?"),
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def valid_day(value):
    require(isinstance(value, str) and date.fromisoformat(value).isoformat() == value,
            "Expected YYYY-MM-DD")


def strings(item, keys):
    for key in keys:
        require(isinstance(item.get(key), str) and item[key].strip(), f"Missing text: {key}")


def unique_list(values, name):
    require(isinstance(values, list)
            and all(isinstance(v, str) and v.strip() for v in values)
            and len(set(values)) == len(values), f"Invalid {name}")
    return values


def validate(data):
    require(type(data.get("version")) is int and data["version"] == 2, "Use ledger version 2")
    require(data.get("language") in ("zh", "en"), "Language must be zh or en")
    require(data.get("sample") in ("census", "systematic", "convenience"), "Sample type")
    strings(data, ("scope", "coverage", "timezone"))
    windows = unique_list(data.get("windows"), "windows")
    require(windows and isinstance(data.get("tasks"), list) and data["tasks"], "No windows/tasks")
    ids = set()
    for i, row in enumerate(data["tasks"], 1):
        strings(row, ("id", "window", "domain", "evidence"))
        require(row["id"] not in ids, f"Duplicate task at row {i}")
        ids.add(row["id"])
        require(row["window"] in windows, f"Unknown window at row {i}")
        if row.get("date") is not None:
            valid_day(row["date"])
        for key, options in CHOICES.items():
            require(row.get(key) in options, f"Invalid {key} at row {i}")
        require(set(unique_list(row.get("stages"), "stages")) <= set(STAGES), "Unknown stage")
        unique_list(row.get("agents"), "agents")
        if row["mode"] == "L4":
            strings(row, ("receipt",))
        if row["correction"] != "?":
            strings(row, ("response",))
        if row["review"] == "pending":
            strings(row, ("queue",))
    require(isinstance(data.get("findings"), list), "Missing findings")
    for f in data["findings"]:
        strings(f, ("observation", "alternative", "test"))
        refs = unique_list(f.get("ids"), "finding references")
        require(refs and set(refs) <= ids, "Finding needs existing task IDs")
    return data


def corrections(rows):
    c = Counter(r["correction"] for r in rows)
    return c["yes"], c["yes"] + c["no"], c["?"]


def classified(rows):
    return [r for r in rows if r["mode"] in MODES]


def quota_days(ledger, export):
    """Only align dates. Never allocate quota to a task or combine products."""
    require(export.get("format") == "token-police-analytics"
            and export.get("schema_version") == 2, "Unsupported Token Police export")
    require(export.get("time_zone") == ledger["timezone"], "Time zone mismatch")
    require(isinstance(export.get("summary"), list), "Expected daily summary")
    dates = Counter(r["date"] for r in ledger["tasks"] if r.get("date"))
    seen, aligned = set(), []
    for series in export["summary"]:
        strings(series, ("agent_id", "limit_key"))
        require(isinstance(series.get("daily"), list), "Missing daily readings")
        for d in series["daily"]:
            valid_day(d["date"])
            key = (d["date"], series["agent_id"], series["limit_key"])
            require(key not in seen, "Duplicate daily quota")
            seen.add(key)
            nums = [d[k] for k in ("confirmed_pp", "unconfirmed_pp", "readings")]
            require(all(type(n) in (int, float) and isfinite(n) and n >= 0 for n in nums)
                    and type(nums[-1]) is int, "Invalid daily quota")
            if key[0] in dates:
                aligned.append((*key, *nums, dates[key[0]]))
    return sorted(aligned)
