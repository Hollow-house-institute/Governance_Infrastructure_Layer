"""Fail-closed readers and decisions for the repository's single-writer shell jobs."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import gmtime, strftime

LOGS = Path("runtime/logs")
DRIFT = Path("runtime/drift/drift.json")
ESCALATIONS = Path("runtime/escalation/escalation.json")
METRICS = Path("telemetry/metrics.log")


class Stop(Exception):
    pass


def unique_fields(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate field")
        data[key] = value
    return data


def count(path):
    if not path.is_file():
        raise Stop(f"missing counter {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        value = data["count"]
        if type(value) is not int or value < 0:
            raise ValueError
        return value
    except (ValueError, TypeError, KeyError) as exc:
        raise Stop(f"invalid counter {path}") from exc


def read_metrics():
    if not METRICS.is_file():
        raise Stop("missing telemetry")
    values = {}
    for line in METRICS.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition(":")
        key = key.strip()
        if not sep or not key or key in values or not value.strip():
            raise Stop("invalid or duplicate metric")
        values[key] = value.strip()
    for field in ("failures", "drift_events", "escalations"):
        if field == "escalations" and field not in values:
            continue  # Two-field standalone fixtures have no escalation snapshot.
        if not re.fullmatch(r"[0-9]+", values.get(field, "")):
            raise Stop(f"missing or invalid {field}")
        values[field] = int(values[field])
    return values


def publish(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        try:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def log(name, line):
    with (LOGS / name).open("a", encoding="utf-8") as stream:
        print(line, file=stream)


def check_counts(drift, escalations):
    if drift > 5:
        raise Stop("Drift threshold exceeded")
    if escalations > 3:
        raise Stop("Escalation threshold exceeded")


def generate(actor, stamp):
    # A failed refresh must never leave yesterday's successful metrics in place.
    METRICS.unlink(missing_ok=True)
    drift, escalations = count(DRIFT), count(ESCALATIONS)
    log("auth.log", f"actor: {actor} | action: telemetry_run | time: {stamp}")
    failures = 0
    for path in sorted(LOGS.glob("*.log")):
        with path.open("rb") as stream:
            failures += sum(b"FAIL" in line for line in stream)
    stability = 100 - failures * 10 - drift * 5 - escalations * 5
    values = {
        "timestamp": stamp, "actor": actor, "failures": failures,
        "drift_events": drift, "escalations": escalations,
        "governance_stability_index": stability,
        "authority_alignment_score": 100 - drift * 10,
        "language_symmetry_score": 100 - failures * 5,
        "status": "STABLE" if stability >= 80 else "WARNING" if stability >= 50 else "CRITICAL",
    }
    publish(METRICS, "".join(f"{key}: {value}\n" for key, value in values.items()))


def enforce(actor, stamp, runtime):
    log("auth.log", f"actor: {actor} | action: threshold_check | time: {stamp}")
    values = read_metrics()
    failures, drift = values["failures"], values["drift_events"]
    if runtime or "escalations" in values:
        before = count(ESCALATIONS)
        if (drift, values.get("escalations")) != (count(DRIFT), before):
            raise Stop("missing or stale counter snapshot")
    elif ESCALATIONS.exists() or DRIFT.exists():
        raise Stop("incomplete counter snapshot")
    else:
        before = None

    if drift:
        log("escalation.log", f"ESCALATION REQUIRED | actor: {actor} | time: {stamp}")
        if before is not None:
            publish(ESCALATIONS, json.dumps({"count": before + 1}) + "\n")
        subprocess.run(["bash", "governance/enforcement/accountability.sh"], check=True)
    if failures >= 2:
        raise Stop(f"failure threshold reached ({failures})")
    if before is not None:
        check_counts(drift, before + int(drift > 0))
    elif drift > 5:
        raise Stop("Drift threshold exceeded")


def main(args):
    LOGS.mkdir(parents=True, exist_ok=True)
    if args == ["check"]:
        check_counts(count(DRIFT), count(ESCALATIONS))
        print("OK: Governance within bounds")
        return
    actor = subprocess.check_output(["whoami"], text=True).strip()
    stamp = strftime("%Y-%m-%dT%H:%M:%SZ", gmtime())
    if args == ["generate"]:
        generate(actor, stamp)
    elif args in (["enforce"], ["enforce", "--runtime"]):
        enforce(actor, stamp, "--runtime" in args)
    else:
        raise Stop("invalid invocation")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (Stop, OSError, ValueError, subprocess.SubprocessError) as exc:
        message = f"STOP AUTHORITY ENFORCED | {exc}"
        print(message, file=sys.stderr)
        try:
            log("stop.log", message)
        except OSError as error:
            print(f"Cannot persist stop: {error}", file=sys.stderr)
        sys.exit(1)
