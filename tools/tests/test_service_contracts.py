"""Tests for tools/service_contracts.py: Volume 5 chapter 9 agrees with the event registry.

Run from the repository root:
    python -m unittest discover -s tools/tests
"""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import service_contracts as sc  # noqa: E402

CH9 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "05-interfaces", "09-service-contracts.md")


def chapter():
    return io.open(CH9, encoding="utf-8").read()


class ServiceContracts(unittest.TestCase):
    def test_chapter_9_agrees_with_the_registry(self):
        self.assertEqual(sc.findings(chapter()), [])

    def test_every_service_has_a_section(self):
        self.assertEqual(sorted(sc.sections(chapter())), sorted(sc.SERVICES))

    def test_a_default_subscription_missing_from_consumes_is_reported(self):
        # trust-service subscribes to ContradictionResolved by default (Table 8.2).
        text = chapter().replace("`RollbackPerformed`, `EvidenceRejected`, `ContradictionResolved`, `ConceptRecorded`",
                                 "`RollbackPerformed`, `EvidenceRejected`, `ConceptRecorded`", 1)
        self.assertNotEqual(text, chapter(), "fixture text not found")
        self.assertTrue(any("trust-service" in f and "ContradictionResolved" in f for f in sc.findings(text)))

    def test_a_produced_type_the_registry_does_not_allow_is_reported(self):
        text = chapter().replace("**Produces.** `EventLogInitialised`,", "**Produces.** `EventLogInitialised`, `TrustRevised`,", 1)
        self.assertTrue(any("TrustRevised" in f for f in sc.findings(text)))

    def test_an_unrouted_extra_consumed_type_is_reported(self):
        # SnapshotTaken goes to the event-service and agenda-service by default and has no
        # routing rule, so the interaction-service cannot receive it by naming it.
        text = chapter().replace("**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `UtteranceReceived`,",
                                 "**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `SnapshotTaken`, `UtteranceReceived`,", 1)
        self.assertNotEqual(text, chapter(), "fixture text not found")
        self.assertTrue(any("SnapshotTaken" in f for f in sc.findings(text)))

    def test_a_list_must_end_cleanly(self):
        import re
        text = re.sub(r"^(\*\*Consumes\.\*\* .*)\.$", r"\1,", chapter(), count=1, flags=re.M)
        self.assertNotEqual(text, chapter(), "fixture text not found")
        self.assertTrue(any("ends with a comma" in f for f in sc.findings(text)))

if __name__ == "__main__":
    unittest.main()
