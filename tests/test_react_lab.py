import asyncio
import unittest

from pilot.core import compare
from pilot.react_lab import summarize


class ReActLabTests(unittest.TestCase):
    def test_action_observation_cycles_end_in_verified_finish(self):
        result = summarize(asyncio.run(compare()))
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["proposal_steps"], result["tool_calls"] + 1)
        self.assertEqual(result["tool_calls"], result["observations"])
        self.assertEqual(result["cycles"][-1]["action"], "finish")
        self.assertIsNotNone(result["citation"])

    def test_denial_never_dispatches(self):
        result = summarize(asyncio.run(compare(scenario="forbidden-operation")))
        self.assertEqual(result["status"], "denied")
        self.assertEqual(result["tool_calls"], 0)
        self.assertEqual(result["observations"], 0)

    def test_exhaustion_preserves_actual_observations(self):
        result = summarize(asyncio.run(compare(max_steps=1)))
        self.assertEqual(result["reason_code"], "STEP_BUDGET_EXHAUSTED")
        self.assertEqual(result["observations"], 1)
        self.assertIsNone(result["citation"])
