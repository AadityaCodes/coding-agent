"""CLI: `python -m harness preflight|depmap` (stdlib argparse, no network)."""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path

from harness.depmap import load_dependency_map
from harness.safety import EnvSnapshot, SafetyGuard

_REPO_ROOT = Path(__file__).resolve().parent.parent
_VENDORED_PYPROJECT = _REPO_ROOT / "vendor" / "TradingAgents" / "pyproject.toml"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="harness", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    pf = sub.add_parser("preflight", help="check the environment is safe/isolated")
    pf.add_argument("--json", action="store_true", help="emit JSON")

    dm = sub.add_parser("depmap", help="print the vendored dependency map")
    dm.add_argument("--json", action="store_true", help="emit JSON")
    dm.add_argument(
        "--pyproject",
        default=str(_VENDORED_PYPROJECT),
        help="path to pyproject.toml (default: vendored TradingAgents)",
    )
    return parser


def _cmd_preflight(args: argparse.Namespace, environ: Mapping[str, str]) -> int:
    guard = SafetyGuard(EnvSnapshot.from_env(environ))
    violations = guard.evaluate()
    safe = not violations
    if args.json:
        print(json.dumps({"safe": safe, "violations": violations}))
    elif safe:
        print("SAFE: environment is isolated for local execution.")
    else:
        print("UNSAFE: " + "; ".join(violations))
    return 0 if safe else 1


def _cmd_depmap(args: argparse.Namespace, environ: Mapping[str, str]) -> int:
    deps = load_dependency_map(args.pyproject)
    if args.json:
        print(json.dumps([dataclasses.asdict(d) for d in deps]))
    else:
        width = max((len(d.name) for d in deps), default=0)
        for d in sorted(deps, key=lambda x: (x.group, x.name)):
            print(f"[{d.group:<8}] {d.name:<{width}} {d.network:<12} {d.purpose}")
    return 0


def main(argv: Sequence[str] | None = None, *, environ: Mapping[str, str] | None = None) -> int:
    env = os.environ if environ is None else environ
    args = _build_parser().parse_args(argv)
    if args.command == "preflight":
        return _cmd_preflight(args, env)
    if args.command == "depmap":
        return _cmd_depmap(args, env)
    return 2  # unreachable: argparse enforces a valid subcommand


def run() -> int:
    """Console-script entry point."""
    return main()
