import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from project_planner import ProjectPlanner
from proposal_generator import ProposalGenerator
from scope_monitor import ScopeMonitor


FIXTURE_PATH = ROOT / "tests" / "fixtures" / "vague_request_collection.json"
CASES = json.loads(FIXTURE_PATH.read_text())


class VagueRequestCollectionTests(unittest.TestCase):
    maxDiff = None

    def _run_case(self, case):
        generator = ProposalGenerator()
        planner = ProjectPlanner()
        monitor = ScopeMonitor()

        proposal = generator.generate_proposal(case["input"])
        plan = planner.create_project_plan(proposal)
        monitor.initialize_scope(plan)
        report = monitor.generate_scope_report(plan["requirements"], plan["tasks"])

        self.assertEqual(proposal["requirements"]["project_type"], case["expected_project_type"])
        self.assertIn(case["expected_feature"], proposal["requirements"]["features"])
        self.assertTrue(proposal["executive_summary"])
        self.assertGreater(proposal["pricing"]["total_price"], 0)
        self.assertTrue(proposal["scope_control"]["change_policy"])
        self.assertGreaterEqual(plan["total_tasks"], 8)
        self.assertTrue(plan["scope_control_plan"]["change_gate_rules"])
        self.assertTrue(report["scope_variance"]["is_within_threshold"])
        self.assertIn("out_of_scope", proposal["project_scope"]["boundaries"])


def _make_test(case):
    def test_method(self):
        self._run_case(case)

    return test_method


for index, case in enumerate(CASES, start=1):
    setattr(
        VagueRequestCollectionTests,
        f"test_collection_run_{index}_{case['name']}",
        _make_test(case),
    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
