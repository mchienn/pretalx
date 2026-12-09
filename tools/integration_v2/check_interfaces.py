"""Check cluster interface call-site execution from coverage.py contexts.

Current implementation provides the C1 interface map. Extend CLUSTERS when
other clusters reach I7. Run from the repository root with --coverage-file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from coverage import CoverageData


ROOT = Path(__file__).resolve().parents[2]
CLUSTERS = {
    "C1": [
        {
            "id": "C1-IF-01",
            "caller": "api.views.access_code.SubmitterAccessCodeViewSet.perform_destroy",
            "callee": "submission.domain.access_code.can_delete_access_code",
            "source": "src/pretalx/api/views/access_code.py",
            "line": 52,
            "real_from_step": 1,
            "test_prefixes": ["test_C1_root_delete_allowed_regression", "test_C1_root_delete_rejected_regression"],
        },
        {
            "id": "C1-IF-02",
            "caller": "submission.domain.access_code.redeem_access_code",
            "callee": "common.exceptions.SubmissionError",
            "source": "src/pretalx/submission/domain/access_code.py",
            "line": 32,
            "real_from_step": 2,
            "test_prefixes": ["test_C1_redeem_invalid_code_raises_interface_error"],
        },
        {
            "id": "C1-IF-03",
            "caller": "submission.domain.access_code.send_access_code",
            "callee": "person.domain.queries.profile.speaker_by_email",
            "source": "src/pretalx/submission/domain/access_code.py",
            "line": 63,
            "real_from_step": 6,
            "test_prefixes": ["test_C1_send_access_code_direct_recipient_regression", "test_C1_send_access_code_matching_speaker_regression"],
        },
        {
            "id": "C1-IF-04",
            "caller": "submission.domain.access_code.send_access_code",
            "callee": "mail.domain.render.build_trusted_mail",
            "source": "src/pretalx/submission/domain/access_code.py",
            "line": 64,
            "real_from_step": 4,
            "test_prefixes": ["test_C1_send_access_code_direct_recipient_regression", "test_C1_send_access_code_matching_speaker_regression"],
        },
        {
            "id": "C1-IF-05",
            "caller": "submission.domain.access_code.send_access_code",
            "callee": "mail.domain.queue.save_draft",
            "source": "src/pretalx/submission/domain/access_code.py",
            "line": 71,
            "real_from_step": 3,
            "test_prefixes": ["test_C1_send_access_code_direct_recipient_regression", "test_C1_send_access_code_matching_speaker_regression", "test_C1_unsaved_mail_is_rejected_by_real_send_module"],
        },
        {
            "id": "C1-IF-06",
            "caller": "submission.domain.access_code.send_access_code",
            "callee": "mail.domain.send.send_draft",
            "source": "src/pretalx/submission/domain/access_code.py",
            "line": 72,
            "real_from_step": 5,
            "test_prefixes": ["test_C1_send_access_code_direct_recipient_regression", "test_C1_send_access_code_matching_speaker_regression", "test_C1_send_draft_dispatch_failure_is_observed", "test_C1_unsaved_mail_is_rejected_by_real_send_module"],
        },
    ]
}


def _matching_contexts(data: CoverageData, source: Path, line: int) -> list[str]:
    source_key = str(source.resolve())
    measured = next(
        (
            path
            for path in data.measured_files()
            if Path(path).resolve() == Path(source_key)
        ),
        None,
    )
    if measured is None:
        return []
    return sorted(data.contexts_by_lineno(measured).get(line, set()))


def inspect_cluster(cluster: str, coverage_file: Path) -> dict:
    data = CoverageData(basename=str(coverage_file))
    data.read()
    interfaces = []
    for definition in CLUSTERS[cluster]:
        source = ROOT / definition["source"]
        contexts = _matching_contexts(data, source, definition["line"])
        eligible = []
        for context in contexts:
            match = re.search(r"\[C1-B(\d+)-", context)
            if not match or int(match.group(1)) < definition["real_from_step"]:
                continue
            if not any(prefix in context for prefix in definition["test_prefixes"]):
                continue
            eligible.append(context.removesuffix("|run"))
        interfaces.append(
            {
                **definition,
                "source": definition["source"],
                "covered": bool(eligible),
                "contexts": eligible,
            }
        )
    passed = sum(interface["covered"] for interface in interfaces)
    return {
        "cluster": cluster,
        "coverage_file": str(coverage_file),
        "interface_count": len(interfaces),
        "covered_interfaces": passed,
        "coverage_percent": round(100 * passed / len(interfaces), 1),
        "all_interfaces_covered": passed == len(interfaces),
        "interfaces": interfaces,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=sorted(CLUSTERS), required=True)
    parser.add_argument("--coverage-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = inspect_cluster(args.cluster, args.coverage_file)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{report['cluster']}: {report['covered_interfaces']}/"
        f"{report['interface_count']} interfaces covered by real-module test contexts"
    )
    if not report["all_interfaces_covered"]:
        for interface in report["interfaces"]:
            if not interface["covered"]:
                print(
                    f"MISSING {interface['id']} line {interface['line']}: "
                    f"{interface['caller']} -> {interface['callee']}"
                )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
