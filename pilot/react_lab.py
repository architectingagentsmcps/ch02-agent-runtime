"""Inspect bounded action/observation cycles, without exposing private reasoning."""

import argparse
import asyncio
import json

from .core import compare


def summarize(report):
    row = next(item for item in report["results"]
               if item["candidate"] == "observation-driven")
    events = row["events"]
    return {
        "mode": row["mode"], "status": row["status"],
        "reason_code": row["reason_code"], "proposal_steps": row["steps"],
        "tool_calls": sum(event["phase"] == "dispatched" for event in events),
        "observations": sum(event["phase"] == "observed" for event in events),
        "cycles": [{"step": phase["step"], "action": phase["operation"],
                    "target": phase["target"], "status": phase["status"],
                    "observation": phase.get("observation")}
                   for phase in row["trace"]],
        "citation": row["citation"],
        "limits": report["allowances"],
        "limitations": ["Deterministic proposal fixture, not a live ReAct model run.",
                        "Events describe actions, not private model reasoning."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=("base", "missing-source", "forbidden-operation"),
                        default="base")
    parser.add_argument("--max-steps", type=int, default=6)
    arguments = parser.parse_args()
    result = summarize(asyncio.run(compare(scenario=arguments.scenario,
                                          max_steps=arguments.max_steps)))
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("completed", "abstained") else 2


if __name__ == "__main__":
    raise SystemExit(main())
