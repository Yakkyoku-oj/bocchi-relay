"""Offline delegation preflight. Inputs are host observations, never dispatch requests."""

from __future__ import annotations

import re


def text(value):
    return isinstance(value, str) and bool(value.strip())


def applicable(name: str, runtime: str, info: dict) -> bool:
    """Filter host-specific entries before ranking, including aliases resolved by the host."""
    if info.get("applicable") is False:
        return False
    if runtime == "codex":
        identifiers = (name, info.get("identity"), info.get("family"))
        if any(re.search(r"claude", value, re.I) for value in identifiers if text(value)):
            return False
    return True


def no_model(reason, skipped=()):
    return {"model": None, "reason": reason, "skipped": list(skipped), "fallback": False}


def select(role: dict | None, host: dict, *, excluded=()) -> dict:
    """Only an ordered, applicable, configured candidate with confirmed capabilities can win."""
    if host.get("permitted") is not True:
        return no_model("not_permitted")
    runtime = host.get("runtime")
    if runtime not in ("codex", "claude-code"):
        return no_model("unknown_runtime")
    if role is None or (isinstance(role, dict) and "models" not in role):
        return no_model("unconfigured")
    if not isinstance(role, dict):
        return no_model("invalid_config")
    models = role["models"]
    effort = role.get("reasoning_effort")
    if not isinstance(models, list) or not all(map(text, models)) or (effort is not None and not text(effort)):
        return no_model("invalid_config")
    if not models:
        return no_model("empty")
    if host.get("model_override") is not True:
        return no_model("not_selectable")
    inventory = host.get("inventory")
    if not isinstance(inventory, dict):
        return no_model("inventory_unverified")

    skipped = []
    for name in dict.fromkeys(models):
        info = inventory.get(name, {})
        if not isinstance(info, dict):
            return no_model("inventory_unverified", skipped)
        if not applicable(name, runtime, info):
            continue
        identity = info.get("identity")
        efforts = info.get("efforts")
        if name not in inventory:
            skipped.append("unavailable")
        elif not text(identity):
            skipped.append("identity_unverified")
        elif identity in excluded:
            skipped.append("participant")
        elif effort and not isinstance(efforts, list):
            skipped.append("effort_unverified")
        elif effort and effort not in efforts:
            skipped.append("effort_unsupported")
        else:
            return {"model": name, "identity": identity, "effort": effort,
                    "reason": "selected", "fallback": bool(skipped), "skipped": skipped}
    return no_model(skipped[-1] if skipped else "no_applicable_model", skipped)


def plan(roles: dict, host: dict, *, participants: list[str], risk: bool) -> dict:
    """Reserve an independent identity before assigning work. This never performs review."""
    if not isinstance(roles, dict):
        roles = {}
    helper = select(roles.get("implementation_helper"), host)
    if risk is False:
        return {"helper": helper, "reviewer": None}

    reviewer_role = roles.get("independent_reviewer")
    if host.get("review_permitted") is not True:
        reviewer = no_model("not_permitted")
    elif host.get("fresh_review") is not True:
        reviewer = no_model("no_fresh_context")
    elif not isinstance(participants, list) or not participants or not all(map(text, participants)):
        reviewer = no_model("participants_unverified")
    else:
        reviewer = select(reviewer_role, host, excluded=participants)

    if not reviewer["model"] and helper["model"]:
        helper = no_model("reviewer_unconfirmed")
    elif helper["model"] and helper["identity"] == reviewer.get("identity"):
        alternative = select(reviewer_role, host, excluded=[*participants, helper["identity"]])
        if alternative["model"]:
            reviewer = alternative
        else:
            helper = no_model("reserved_for_review")
    return {"helper": helper, "reviewer": reviewer}
