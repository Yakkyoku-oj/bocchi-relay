"""Synthetic host capabilities. No dispatch, service, or user configuration."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/execute-implementation-bundle/scripts"))
from plan_delegation import plan, select  # noqa: E402


def available(identity, *efforts):
    return {"identity": identity, "efforts": list(efforts)}


def host():
    return {
        "runtime": "codex", "permitted": True, "model_override": True,
        "inventory": {
            "Claude-example": available("claude-example", "high"),
            "alias": available("vendor/CLAUDE-example", "high"),
            "local": available("A", "medium", "high"),
            "other": available("B", "medium"),
        },
    }


class SelectionTest(unittest.TestCase):
    def test_shared_order_is_local_to_the_runtime(self):
        shared = {"models": ["Claude-example", "alias", "local", "other"]}
        env = host()
        result = select(shared, env)
        self.assertEqual(result["model"], "local")
        self.assertEqual(result["skipped"], [])
        self.assertFalse(result["fallback"])
        self.assertEqual(select(shared, dict(env, runtime="claude-code"))["model"], "Claude-example")
        self.assertEqual(shared["models"][0], "Claude-example")
        self.assertEqual(select({"models": ["Claude-example"]}, env)["reason"], "no_applicable_model")
        self.assertEqual(select({"models": ["local"]}, env)["model"], "local")

    def test_unavailable_and_unsupported_candidates_keep_config_order(self):
        env = host()
        role = {"models": ["Claude-example", "missing", "other", "local"], "reasoning_effort": "high"}
        result = select(role, env)
        self.assertEqual(result["skipped"], ["unavailable", "effort_unsupported"])
        self.assertTrue(result["fallback"])
        self.assertEqual(result["model"], "local")
        self.assertEqual(result["effort"], "high")
        result = select(dict(role, models=["other"]), env)
        self.assertEqual(result["reason"], "effort_unsupported")
        self.assertIsNone(result["model"])
        self.assertFalse(result["fallback"])

    def test_missing_denied_unknown_and_unselectable_are_distinct(self):
        env = host()
        role = {"models": ["local"]}
        for configured, options, expected in (
            (None, {}, "unconfigured"), ({"models": []}, {}, "empty"),
            ({"models": ["not-listed"]}, {}, "unavailable"),
            ({"models": "local"}, {}, "invalid_config"),
            (role, {"permitted": False}, "not_permitted"),
            (role, {"permitted": None}, "not_permitted"),
            (role, {"model_override": False}, "not_selectable"),
            (role, {"inventory": None}, "inventory_unverified"),
            (dict(role, reasoning_effort="high"), {"inventory": {"local": {"identity": "A"}}},
             "effort_unverified"),
            (role, {"runtime": "unknown"}, "unknown_runtime"),
        ):
            with self.subTest(expected=expected):
                result = select(configured, dict(env, **options))
                self.assertIsNone(result["model"])
                self.assertEqual(result["reason"], expected)
                self.assertFalse(result["fallback"])

    def test_example_retains_the_existing_roles_shape(self):
        roles = json.loads((ROOT / "config.example.json").read_bytes())["roles"]
        for name in ("implementation_helper", "independent_reviewer"):
            role = roles[name]
            self.assertIsInstance(role["models"], list)
            self.assertTrue(all(isinstance(value, str) for value in role["models"]))
            self.assertIsNone(select(role, host())["model"])


class IndependenceTest(unittest.TestCase):
    def setUp(self):
        self.env = dict(host(), review_permitted=True, fresh_review=True)
        self.env["inventory"]["another-session"] = available("A", "low")
        self.roles = {
            "implementation_helper": {"models": ["other"]},
            "independent_reviewer": {"models": ["Claude-example", "another-session", "other"]},
        }

    def test_reserve_the_last_eligible_reviewer(self):
        proposed = plan(self.roles, self.env, participants=["A"], risk=True)
        self.assertIsNone(proposed["helper"]["model"])
        self.assertEqual(proposed["helper"]["reason"], "reserved_for_review")
        self.assertEqual(proposed["reviewer"]["model"], "other")
        self.assertEqual(proposed["reviewer"]["identity"], "B")
        normal = plan(self.roles, self.env, participants=["A"], risk=False)
        self.assertEqual(normal["helper"]["model"], "other")
        self.assertIsNone(normal["reviewer"])

    def test_exclude_all_participants_even_with_a_different_effort_or_session(self):
        self.roles["independent_reviewer"]["reasoning_effort"] = "low"
        self.env["inventory"]["other"] = available("B", "low")
        result = plan(self.roles, self.env, participants=["A", "B"], risk=True)
        self.assertIsNone(result["reviewer"]["model"])
        self.assertEqual(result["reviewer"]["reason"], "participant")
        self.assertIsNone(result["helper"]["model"])
        self.env["inventory"]["third"] = available("C", "low")
        self.roles["independent_reviewer"]["models"].append("third")
        result = plan(self.roles, self.env, participants=["A"], risk=True)
        self.assertEqual(result["helper"]["identity"], "B")
        self.assertEqual(result["reviewer"]["identity"], "C")

    def test_only_claude_or_the_parent_remains(self):
        role = self.roles["independent_reviewer"]
        role["models"] = ["Claude-example", "another-session"]
        result = plan(self.roles, self.env, participants=["A"], risk=True)
        self.assertIsNone(result["reviewer"]["model"])
        self.assertEqual(result["reviewer"]["skipped"], ["participant"])
        self.env["runtime"] = "claude-code"
        result = plan(self.roles, self.env, participants=["A"], risk=True)
        self.assertEqual(result["reviewer"]["model"], "Claude-example")
        self.assertFalse(result["reviewer"]["fallback"])

    def test_unknown_or_unauthorized_review_is_never_counted(self):
        for setup, participants, reason in (
            ({"review_permitted": False}, ["A"], "not_permitted"),
            ({"fresh_review": False}, ["A"], "no_fresh_context"),
            ({"inventory": None}, ["A"], "inventory_unverified"),
            ({}, [], "participants_unverified"),
            ({}, ["A", None], "participants_unverified"),
        ):
            with self.subTest(reason=reason):
                result = plan(self.roles, dict(self.env, **setup), participants=participants, risk=True)
                self.assertEqual(result["reviewer"]["reason"], reason)
                self.assertIsNone(result["reviewer"]["model"])
                self.assertIsNone(result["helper"]["model"])
