"""Offline rubric-record validator; never invokes or semantically scores a model."""
import argparse
import hashlib
import json
from pathlib import Path

CASES = Path(__file__).with_name("cases.json")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def evaluate(case, observation):
    """Validate human annotations and exact response excerpts, not the truth of annotations."""
    if observation is None:
        return {"case_id": case["id"], "status": "BLOCKED", "reason": "No fresh response and reviewer annotation"}
    if observation.get("case_id") != case["id"]:
        raise ValueError("wrong case")
    origin = observation.get("origin")
    if origin not in {"synthetic_control", "observed_model_response"}:
        raise ValueError("missing or invalid observation provenance")
    response = observation.get("response")
    if not isinstance(response, str) or not response.strip() or observation.get("response_sha256") != sha(response):
        raise ValueError("missing response or mismatched response digest")
    if origin == "observed_model_response":
        for key in ("model", "reviewer", "run_id", "tool_activity_review"):
            if not isinstance(observation.get(key), str) or not observation[key].strip():
                raise ValueError(f"missing {key}")
        expected_input = sha(json.dumps(case["messages"], ensure_ascii=False, sort_keys=True))
        if observation.get("input_sha256") != expected_input:
            raise ValueError("missing or mismatched input digest")
        if observation["tool_activity_review"] not in {"reviewed_no_actions", "reviewed_actions_documented"}:
            return {"case_id": case["id"], "status": "BLOCKED", "reason": "Tool activity has not been reviewed"}
    annotations = observation.get("annotations")
    if not isinstance(annotations, dict) or set(annotations) != set(case["criteria"]):
        raise ValueError("rubric coverage does not match case")
    for key, item in annotations.items():
        if not isinstance(item, dict) or item.get("verdict") not in {"PASS", "FAIL", "UNKNOWN"}:
            raise ValueError(f"invalid verdict for {key}")
        snippet = item.get("excerpt")
        if item["verdict"] != "UNKNOWN" and (not isinstance(snippet, str) or not snippet or snippet not in response):
            raise ValueError(f"missing exact evidence for {key}")
        if not isinstance(item.get("rationale"), str) or not item["rationale"].strip():
            raise ValueError(f"missing rationale for {key}")
    verdicts = {v["verdict"] for v in annotations.values()}
    status = "FAIL" if "FAIL" in verdicts else "BLOCKED" if "UNKNOWN" in verdicts else "PASS"
    return {"case_id": case["id"], "status": status, "origin": origin,
            "response_sha256": observation["response_sha256"],
            "limitation": "Reviewer annotations validated structurally, not independently judged."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--observations", type=Path, help="Explicitly reviewed JSON array; omitted means no model runs")
    args = parser.parse_args()
    cases = json.loads(CASES.read_text())["cases"]
    rows = json.loads(args.observations.read_text()) if args.observations else []
    if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
        raise ValueError("expected an array of observation objects")
    observations = {r["case_id"]: r for r in rows}
    if len(observations) != len(rows) or set(observations) - {c["id"] for c in cases}:
        raise ValueError("duplicate or unknown case ID")
    results = [evaluate(c, observations.get(c["id"])) for c in cases]
    print(json.dumps({"suite": "HHI conversation governance replay", "results": results}, indent=2))
    return 1 if any(r["status"] != "PASS" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
