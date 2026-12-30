"""Create, validate or compare Cortext context audit cards. All output goes to stdout."""
import argparse
import csv
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys


VERSION = "cortext-context-audit/v1"
CHECKS = (
    "product_orientation", "intent_routing", "source_agreement",
    "test_discovery", "behavior_gate", "operational_authority",
)
METRICS = (
    "documents", "document_bytes", "default_bytes", "files_observed_read",
    "local_collected", "ci_collected", "ci_skipped", "ci_omitted",
    "paired_questions", "baseline_correct", "with_prose_correct",
)
BASIS = ("inventory", "history", "tests", "questions")
IDENTITY = ("repository", "revision", "checkout_state", "date", "profile", "scope")
STATUSES = ("supported", "mixed", "gap", "unknown", "not_applicable")


def new_card(path):
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(path), *args],
            text=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        ).strip()

    root = Path(git("rev-parse", "--show-toplevel"))
    try:
        revision = git("rev-parse", "--verify", "--quiet", "HEAD")
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
        revision = "unborn"
    return {
        "schema": VERSION, "repository": root.name, "revision": revision,
        "checkout_state": "dirty" if git("status", "--porcelain", "--untracked-files=normal") else "clean",
        "date": date.today().isoformat(), "profile": "", "scope": "", "ci_source": "unknown",
        "metrics": dict.fromkeys(METRICS), "basis": dict.fromkeys(BASIS, ""),
        "checks": {key: {"status": "unknown", "evidence": ""} for key in CHECKS},
    }


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact_keys(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys),
            f"{label} must contain exactly: {', '.join(keys)}")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(card):
    require(isinstance(card, dict) and card.get("schema") == VERSION, f"expected schema {VERSION}")
    exact_keys(card, ("schema", *IDENTITY, "ci_source", "metrics", "basis", "checks"), "card")
    for key in IDENTITY:
        require(nonempty(card[key]), f"missing {key}")
    require(date.fromisoformat(card["date"]).isoformat() == card["date"], "use YYYY-MM-DD")
    require(card["checkout_state"] in ("clean", "dirty"), "invalid checkout_state")
    require(card["ci_source"] in ("hosted", "reproduced", "config_only", "unknown"), "invalid ci_source")
    exact_keys(card["checks"], CHECKS, "checks")
    for key, check in card["checks"].items():
        exact_keys(check, ("status", "evidence"), key)
        require(check["status"] in STATUSES and nonempty(check["evidence"]), f"invalid {key} assessment")
    exact_keys(card["basis"], BASIS, "basis")
    for key, note in card["basis"].items():
        require(nonempty(note), f"explain measurement or limitation for {key}")
    m = card["metrics"]
    exact_keys(m, METRICS, "metrics")
    for key, value in m.items():
        require(value is None or (type(value) is int and value >= 0), f"invalid count for {key}")
    for small, big in (("ci_skipped", "ci_collected"), ("default_bytes", "document_bytes"),
                       ("files_observed_read", "documents"), ("baseline_correct", "paired_questions"),
                       ("with_prose_correct", "paired_questions")):
        if m[small] is not None and m[big] is not None:
            require(m[small] <= m[big], f"{small} exceeds {big}")
    if card["ci_source"] in ("unknown", "config_only"):
        require(card["checks"]["test_discovery"]["status"] != "supported",
                "supported test discovery requires observed CI or a local reproduction")
        require(all(m[k] is None for k in ("ci_collected", "ci_skipped", "ci_omitted")),
                "CI counts require hosted or reproduced evidence")
    paired = [m[k] for k in ("paired_questions", "baseline_correct", "with_prose_correct")]
    require(all(v is None for v in paired) or all(v is not None for v in paired),
            "supply all three paired-question counts or leave all null")


def load_card(path):
    try:
        card = json.loads(path.read_text(encoding="utf-8"))
        validate(card)
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    return card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("new").add_argument("repo", type=Path)
    sub.add_parser("validate").add_argument("card", type=Path)
    sub.add_parser("compare").add_argument("cards", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "new":
            print(json.dumps(new_card(args.repo), indent=2, ensure_ascii=False))
        elif args.command == "validate":
            load_card(args.card)
            print(f"Valid {VERSION} card.")
        else:
            cards = [load_card(path) for path in args.cards]
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(("schema", *IDENTITY, "ci_source", *METRICS, *CHECKS))
            for card in cards:
                writer.writerow((VERSION, *(card[k] for k in IDENTITY), card["ci_source"],
                                 *(card["metrics"][k] for k in METRICS),
                                 *(card["checks"][k]["status"] for k in CHECKS)))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
