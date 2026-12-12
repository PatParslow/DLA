"""Tests for tools/payload_schemas.py: Volume 5's payload tables become JSON Schemas.

Run from the repository root:
    python -m unittest discover -s tools/tests
"""
import os
import sys
import copy
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import payload_schemas as ps  # noqa: E402

BASE = "https://dla.example/schema/v1/"


class TypeExpressions(unittest.TestCase):
    """Given a Type cell from a payload table, the generator gives its JSON Schema."""

    def t(self, expr):
        return ps.type_schema(expr, ps.Context())

    def test_json_types(self):
        self.assertEqual(self.t("string"), {"type": "string"})
        self.assertEqual(self.t("integer"), {"type": "integer"})
        self.assertEqual(self.t("boolean"), {"type": "boolean"})
        self.assertEqual(self.t("object"), {"type": "object"})

    def test_common_type_is_a_reference_to_chapter_2(self):
        self.assertEqual(self.t("Rational"), {"$ref": BASE + "Rational"})
        self.assertEqual(self.t("Opinion"), {"$ref": BASE + "Opinion"})

    def test_array_and_set(self):
        self.assertEqual(self.t("[string]"), {"type": "array", "items": {"type": "string"}})
        s = self.t("{ElementRef<claim>}")
        self.assertEqual(s["type"], "array")
        self.assertTrue(s["uniqueItems"])
        self.assertTrue(s["x-set"])

    def test_element_ref_kinds_are_enforced(self):
        v = ps.validator(self.t("ElementRef<claim\\|stance>"))
        self.assertTrue(v.is_valid("dla.pat-01/claim/0000000001"))
        self.assertTrue(v.is_valid("dla.pat-01/stance/0000000001"))
        self.assertTrue(v.is_valid("@self:claim"))
        self.assertFalse(v.is_valid("dla.pat-01/trust/0000000001"))
        self.assertFalse(v.is_valid("@self:trust"))

    def test_union_with_pending_ref(self):
        v = ps.validator(self.t("ElementRef<claim> \\| PendingRef"))
        self.assertTrue(v.is_valid("dla.pat-01/claim/0000000001"))
        self.assertTrue(v.is_valid({"pending_key": "perception-gateway/pg-01.e3/000000000412"}))
        self.assertFalse(v.is_valid({"pending_key": "x", "extra": 1}))

    def test_inline_enumeration(self):
        self.assertEqual(self.t("`phrased` \\| `template`"), {"enum": ["phrased", "template"]})

    def test_named_enumeration_from_section_2_14(self):
        self.assertEqual(self.t("Claim `classification`"),
                         {"enum": ["foundational", "operational", "ephemeral"]})

    def test_single_value_is_a_constant(self):
        self.assertEqual(self.t("`open`"), {"const": "open"})

    def test_unknown_type_is_reported_not_guessed(self):
        ctx = ps.Context()
        s = ps.type_schema("Frobnicator", ctx, where="X.f")
        self.assertEqual(s, {"type": "object"})
        self.assertEqual(ctx.loose, ["X.f: Frobnicator"])


class EventSchemas(unittest.TestCase):
    """Given Volume 5, every event type gets a payload schema built from its table."""

    @classmethod
    def setUpClass(cls):
        cls.schemas, cls.loose = ps.build_all(ps.default_docs())

    def test_every_registered_type_has_a_schema(self):
        from event_registry import R
        self.assertEqual(sorted(self.schemas), sorted(R))

    def test_required_optional_and_nullable_follow_the_req_column(self):
        s = self.schemas["ClaimRecorded"]
        self.assertIn("claim", s["required"])
        self.assertNotIn("validity", s["required"])
        self.assertIn("proposal", s["required"])  # N: required but nullable
        v = ps.validator(s["properties"]["proposal"])
        self.assertTrue(v.is_valid(None))

    def test_undeclared_fields_are_rejected(self):
        # EVT-TYP-01: a payload has no fields beyond its schema.
        self.assertIs(self.schemas["ClaimRecorded"]["additionalProperties"], False)

    def test_schema_ids_follow_volume_5(self):
        self.assertEqual(self.schemas["ClaimRecorded"]["$id"], BASE + "payload/ClaimRecorded-1.0")

    def test_every_example_payload_conforms(self):
        failures = ps.check_examples(ps.default_docs(), self.schemas)
        self.assertEqual(failures, [], "\n".join(failures[:40]))

    def test_no_field_is_loosely_typed(self):
        self.assertEqual(self.loose, [], "\n".join(self.loose))


# Fields typed `object` whose content is kind-specific and not yet given a schema.
# Volume 10, chapter 3, section 3.4 requires each to be typed before the phase that
# builds its producer reaches its exit gate; the list may shrink and must not grow.
FREE_FORM = {
    "BeliefRevised.thresholds", "ClaimClassificationProposed.criteria", "CommunityProposed.signals",
    "CommunityRevised.changes", "DisclosureGranted.scope", "EscalationCompleted.tokens",
    "EscalationRequested.contract", "ExternalSignalReceived.body", "FederatedMessageReceived.sender_confidence",
    "FederatedMessageReceived.sig", "FederatedMessageSent.dp", "Finding.statistics", "FreezeRequested.statistics",
    "GoalRevised.changes", "IdentityRevised.reasoning_access", "IdentityRevisionProposed.change",
    "InteractionOutcomeObserved.result", "MethodRevised.changes", "ModelCallCompleted.contract",
    "ParticipationRevised.signals", "PeerTrustNegotiated.initial_trust", "PeerTrustNegotiated.terms",
    "PlannedStep.bindings", "PrivacyRequestReceived.details", "QuestionRaised.required",
    "RelationshipChanged.attributes", "RelationshipProposed.attributes", "RoleInferred.new_role",
}


class Mutations(unittest.TestCase):
    """Given a conforming example, when one rule is broken, then its schema rejects it."""

    @classmethod
    def setUpClass(cls):
        cls.schemas, _ = ps.build_all(ps.default_docs())
        cls.examples = ps.examples(ps.default_docs())

    def example(self, t):
        return copy.deepcopy(next(d["payload"] for d in self.examples if d["type"] == t))

    def valid(self, t, payload):
        return ps.validator(self.schemas[t]).is_valid(payload)

    def test_the_unchanged_example_is_valid(self):
        self.assertTrue(self.valid("ClaimRecorded", self.example("ClaimRecorded")))

    def test_missing_required_field(self):
        p = self.example("ClaimRecorded")
        del p["content_hash"]
        self.assertFalse(self.valid("ClaimRecorded", p))

    def test_undeclared_field(self):
        p = self.example("ClaimRecorded")
        p["mood"] = "confident"
        self.assertFalse(self.valid("ClaimRecorded", p))

    def test_value_outside_a_closed_enumeration(self):
        p = self.example("ClaimRecorded")
        p["classification"] = "permanent"
        self.assertFalse(self.valid("ClaimRecorded", p))

    def test_reference_of_the_wrong_kind(self):
        p = self.example("ClaimRecorded")
        p["claim"] = "dla.pat-01/trust/0000000001"
        self.assertFalse(self.valid("ClaimRecorded", p))

    def test_unreduced_rational_is_caught_by_the_canonical_check(self):
        # JSON Schema checks a Rational's form; lowest terms is checked by the canonical-form
        # check that runs with it (Volume 5, EVT-TYP-02).
        p = self.example("ClaimRecorded")
        p["confidence"]["b"] = "2/4"
        self.assertNotEqual(ps.canonical_errors(p), [])

    def test_unsorted_set(self):
        p = self.example("ReviewCompleted")
        about = p["findings"][0]["about"]
        p["findings"][0]["about"] = list(reversed(about))
        self.assertFalse(self.valid("ReviewCompleted", p))

    def test_nullable_field_present_as_null_is_valid_but_absent_is_not(self):
        p = self.example("ClaimRecorded")
        p["proposal"] = None
        self.assertTrue(self.valid("ClaimRecorded", p))
        del p["proposal"]
        self.assertFalse(self.valid("ClaimRecorded", p))


class FreeForm(unittest.TestCase):
    def test_free_form_fields_only_shrink(self):
        ps.build_all(ps.default_docs())
        extra = set(ps.build_all.free_form) - FREE_FORM
        self.assertEqual(extra, set(), "new free-form object fields: give them a schema")


if __name__ == "__main__":
    unittest.main()
