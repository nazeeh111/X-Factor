#!/usr/bin/env python3
"""Replay public writing-study evidence and optionally capture a new writer request."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
SIGNED_BIBLIOGRAPHY = br"""\begin{thebibliography}{1}
\bibitem{kahan1965} William Kahan.
\newblock Pracniques: Further Remarks on Reducing Truncation Errors.
\newblock \emph{Communications of the ACM}, 8(1):40, 1965.
\end{thebibliography}
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def json_bytes(data):
    return (json.dumps(data, indent=2) + "\n").encode()


def check_signed_pulse(work, sources, pulse):
    releases = {release: pulse.fixture(release) for release in ("A", "B")}
    a, b = (data["input_traces"] for data in releases.values())
    require([key for key in a if a[key] != b[key]] == ["S01", "S02"]
            and all(Counter(a[key]) == Counter(b[key]) for key in a),
            "The correction must reorder only S01 and S02 and preserve their values")
    results = {}
    expected = {
        "A": ([4, 3.25, 12], [8, 0, 0], [0, 4, 4]),
        "B": ([4, 2.75, 12], [6, 0.25, 1], [0, 2, 6]),
    }
    for release, data in releases.items():
        require(sha(json_bytes(data)) == sources["signed_pulse_data_sha256"][release],
                f"Frozen pulse data differ for release {release}")
        result = pulse.certificate(data)
        metrics = result["metrics"]
        ordinary, compensated, paired = expected[release]
        fields = ("exact", "mean_absolute_error_counts", "max_absolute_error_counts")
        require(all(metrics[kind]["total"] == 8 for kind in ("ordinary", "compensated"))
                and [metrics["ordinary"][key] for key in fields] == ordinary
                and [metrics["compensated"][key] for key in fields] == compensated
                and [result["paired_comparison"][key] for key in
                     ("ordinary_better", "compensated_better", "ties")] == paired,
                f"Writing-study numbers differ for release {release}")
        results[release] = result

    for release, data in releases.items():
        (work / "data.json").write_bytes(json_bytes(data))
        (work / "objective.txt").write_text(pulse.OBJECTIVE, encoding="utf-8")
        for offered, certificate in results.items():
            request = {"objective": pulse.OBJECTIVE, "response": {"certificate": certificate}}
            expected_status = "verified" if release == offered else "unresolved"
            require(pulse.verify(request, work)["status"] == expected_status,
                    f"Certificate control failed for current {release}, offered {offered}")
    return results


def check_grades(documents, receipts):
    signed = read_json(HERE / "reviews/signed-pulse.json")
    physics = read_json(HERE / "reviews/physics.json")
    rubric = read_json(HERE / "rubrics/physics.json")
    sources = receipts["frozen_source_fingerprints"]
    require(signed["frozen_fixture"]["manifest_sha256"] == sources["signed_pulse_input_manifest_sha256"]
            and signed["frozen_fixture"]["rubric_sha256"] == sha((HERE / "rubrics/signed-pulse.md").read_bytes()),
            "Signed-pulse rubric or historical manifest linkage differs")
    require(physics["common_manifest_sha256"] == sources["physics_input_manifest_sha256"]
            and physics["rubric_sha256"] == sha((HERE / "rubrics/physics.json").read_bytes())
            and physics["original_check_sha256"] == sources["physics_independent_check_sha256"]
            and physics["original_result_sha256"] == sources["physics_independent_result_sha256"],
            "Physics rubric, historical inputs or independent result linkage differs")
    scores = {}
    for case, document in documents.items():
        run = receipts["runs"][case]
        anonymous = run["anonymous_id"]
        digest = sha(document)
        require(digest == run["scored_draft_sha256"], f"Scored manuscript digest differs for {case}")
        if case.endswith("-physics"):
            result = next(row for row in physics["submissions"] if row["anonymous_id"] == anonymous)
            require(result["sha256"] == digest, f"Physics grade digest differs for {case}")
            criteria_fields = ("id", "category", "criterion")
            require([tuple(item[key] for key in criteria_fields) for item in result["criteria"]]
                    == [tuple(item[key] for key in criteria_fields) for item in rubric["items"]],
                    f"Physics criteria differ for {case}")
            categories = defaultdict(list)
            for item in result["criteria"]:
                require(item["score"] in (0, 1, 2), f"Physics item out of range for {case}")
                categories[item["category"]].append(item["score"])
            percentages = {kind: 50 * sum(points) / len(points) for kind, points in categories.items()}
            mean = sum(percentages.values()) / len(rubric["categories"])
            require(percentages == result["category_percentages"] and mean == result["overall_percent"],
                    f"Physics grade total differs for {case}")
            scores[case] = f"{mean:g}/100"
        else:
            result = signed["submissions"][anonymous]
            points = [item["point"] for item in result["criteria"].values()]
            require(result["sha256"] == digest and result["release"] == case[-1].upper()
                    and set(points) <= {0, 1} and len(points) == result["maximum"] == 12
                    and sum(points) == result["score"], f"Signed-pulse grade differs for {case}")
            scores[case] = f"{result['score']}/12"
    return scores


def check_hosted_build(documents, receipts):
    rows = read_json(HERE / "compile.json")["hosted_tex_live"]["drafts"]
    by_case = {row["case"]: row for row in rows}
    require(len(rows) == len(by_case) and by_case.keys() == documents.keys(),
            "Hosted TeX Live receipt must cover each manuscript once")
    checked_bytes = []
    receipt_only = []
    for case, document in documents.items():
        row = by_case[case]
        original_fingerprint = receipts["runs"][case]["parsed_draft_sha256"]
        require(row["sha256"] == original_fingerprint, f"Hosted source fingerprint differs for {case}")
        if case.startswith("po-"):
            require(document.endswith(b"\n") and sha(document[:-1]) == original_fingerprint,
                    f"Public newline normalization differs for {case}")
            checked_bytes.append(case)
        elif case == "xf-physics":
            require(sha(document) == original_fingerprint, f"Original source differs for {case}")
            checked_bytes.append(case)
        else:
            receipt_only.append(case)
        # The hosted workflow ran pdfLaTeX three times and BibTeX when requested.
        expected_passes = 4 if b"\\bibliography{" in document else 3
        require(row["exit_codes"] == [0] * expected_passes and row["pages"] == 2
                and row["unresolved_refs"] is False, f"Hosted build did not pass for {case}")
    return {
        "original_sha256_verified_from_public_text": checked_bytes,
        "original_sha256_linked_between_receipts": receipt_only,
    }


def capture_new_case(output, upstream, historical, pulse):
    """Generate a new four-trace demo and capture it at the upstream SDK boundary."""
    output.mkdir()
    inputs = output / "inputs"
    (inputs / "figures").mkdir(parents=True)
    title = "Four-trace accumulator demonstration"
    keys = ("S01", "S03", "C01", "C03")
    source = pulse.fixture("B")["input_traces"]
    traces = {key: source[key] for key in keys}
    outcomes = {key: {name: value for name, value in pulse.replay(trace).items() if name != "steps"}
                for key, trace in traces.items()}
    files = {
        "outline.json": json_bytes({
            "title": title,
            "section_plan": {"Results": ["Present paired totals and interpret the observed error"]},
            "citation_candidates": [],
        }),
        "idea.md": b"Compare ordinary and compensated binary64 addition on four synthetic pulse traces.\n",
        "experimental_log.md": json_bytes({"ordered_pulses": traces, "computed_totals_counts": outcomes}),
        "conference_guidelines.md": b"Fill the Results paragraph. Scope the conclusions to these four traces.\n",
        "citation_map.json": b"{}\n",
        "figures/info.json": b"[]\n",
        "template.tex": (
            "\\documentclass{article}\n\\title{" + title
            + "}\n\\author{}\n\\date{}\n\\begin{document}\n\\maketitle\n\\section{Results}\n\\end{document}\n"
        ).encode(),
    }
    for name, data in files.items():
        (inputs / name).write_bytes(data)
    subprocess.run([
        sys.executable, str(HERE / "run_section.py"), "capture",
        str(inputs), str(output / "capture"), "--upstream", str(upstream), "--model", "gpt-6.2-sol",
    ], check=True, capture_output=True)
    request_path = output / "capture/request.json"
    request = read_json(request_path)
    require(request["upstream_commit"] == historical["commit"]
            and request["upstream_sha256"] == historical["source_files_sha256"],
            "New request upstream source fingerprints differ")
    messages = request["sdk_request"]["messages"]
    user_text = messages[1]["content"][0]["text"]
    require(request["packet_sha256"] == {name: sha(data) for name, data in files.items()}
            and [message["role"] for message in messages] == ["system", "user"]
            and title in user_text and files["experimental_log.md"].decode() in user_text,
            "Upstream SDK request did not include the new scientific packet")
    return {"upstream_commit": historical["commit"], "new_request_sha256": sha(request_path.read_bytes())}


def try_build(folder, tex, bibliography):
    folder.mkdir(parents=True)
    (folder / "draft.tex").write_bytes(tex)
    (folder / "references.bib").write_bytes(bibliography)
    run = subprocess.run([
        "tectonic", "--only-cached", "--untrusted", "--keep-logs", "--keep-intermediates", "draft.tex",
    ], cwd=folder, capture_output=True, text=True)
    log = folder / "draft.log"
    biblog = folder / "draft.blg"
    aux = folder / "draft.aux"
    details = log.read_text() if log.exists() else ""
    bibtex = biblog.read_text() if biblog.exists() else ""
    command_lines = (run.stdout + run.stderr).splitlines()
    citations = {key.strip() for match in re.findall(rb"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", tex)
                 for key in match.decode().split(",")}
    bibcite = set(re.findall(r"\\bibcite\{([^}]+)\}", aux.read_text() if aux.exists() else ""))
    pdf = folder / "draft.pdf"
    return {
        "source_sha256": sha(tex),
        "exit_code": run.returncode,
        "pdf_created": pdf.is_file(),
        "unresolved_citation_keys": sorted(citations - bibcite),
        "warnings_and_errors": list(dict.fromkeys(
            [line for line in command_lines if line.startswith(("warning:", "error:"))]
            + [line for line in bibtex.splitlines() if "couldn't open style file" in line]
        )),
        "undefined_reference_warning": bool(re.search(r"undefined references", details)),
    }


def check_render(root, tex, bibliography, physics):
    direct = try_build(root / "unmodified", tex, bibliography)
    report = {"unmodified": direct}
    if "cmss10" in " ".join(direct["warnings_and_errors"]) and physics:
        preview = tex.replace(b"\\begin{document}", b"\\DeclareMathAlphabet{\\mathsf}{OT1}{cmr}{m}{n}\n"
                              b"\\begin{document}", 1)
        report["rendering_aid"] = "Cached Computer Modern Roman for math sans in a temporary copy"
    elif any("plain.bst" in item for item in direct["warnings_and_errors"]) and not physics:
        preview = tex.replace(b"\\bibliographystyle{plain}\n\\bibliography{references}", SIGNED_BIBLIOGRAPHY)
        report["rendering_aid"] = "Inline Kahan entry from supplied BibTeX metadata in a temporary copy"
    else:
        preview = None

    verified = direct
    if preview is not None:
        require(preview != tex, f"Missing expected render aid anchor in {root.name}")
        verified = report["controlled_preview"] = try_build(root / "controlled", preview, bibliography)
    require(verified["exit_code"] == 0 and verified["pdf_created"]
            and not verified["unresolved_citation_keys"] and not verified["undefined_reference_warning"],
            f"Could not build a citation-complete PDF for {root.name}: {verified}")
    return report



def build_reports(output, documents):
    available = subprocess.run(["tectonic", "--version"], capture_output=True, check=True, text=True)
    bibliography = (HERE / "references.bib").read_bytes()
    return {
        "tool": available.stdout.strip(),
        "drafts": {
            case: check_render(output / case, document, bibliography, case.endswith("-physics"))
            for case, document in documents.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, help="pinned PaperOrchestra checkout for a new writer request")
    parser.add_argument("--new-case", type=Path, help="fresh output directory for a new synthetic writer request")
    parser.add_argument("--compile", action="store_true", help="try cached TeX builds of public manuscripts")
    parser.add_argument("--render-dir", type=Path, help="retain builds in a fresh directory (implies --compile)")
    options = parser.parse_args()
    if bool(options.upstream) != bool(options.new_case):
        parser.error("Supply --upstream and --new-case together to capture a new request")
    sys.path.insert(0, str(HERE.parent / "learning-practice"))
    import pulse_checker

    try:
        with TemporaryDirectory(prefix="manuscript-replay-") as temporary:
            work = Path(temporary)
            receipts = read_json(HERE / "receipts.json")
            for name, digest in receipts["public_files_sha256"].items():
                require(sha((HERE / name).read_bytes()) == digest, f"Public source digest differs: {name}")
            documents = {path.stem: path.read_bytes() for path in sorted((HERE / "drafts").glob("*.tex"))}
            require(documents.keys() == receipts["runs"].keys() and len(documents) == 6,
                    "The public package must contain all six scored manuscripts")
            result = {
                "status": "verified",
                "scores": check_grades(documents, receipts),
                "signed_pulse": check_signed_pulse(work, receipts["frozen_source_fingerprints"], pulse_checker),
                "hosted_build": check_hosted_build(documents, receipts),
            }
            if options.new_case:
                result["new_writer_request"] = capture_new_case(
                    options.new_case, options.upstream, receipts["historical_upstream"], pulse_checker,
                )
            if options.compile or options.render_dir:
                output = options.render_dir or work / "builds"
                output.mkdir()
                result["rendering"] = build_reports(output, documents)
            print(json.dumps(result, indent=2))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            detail = error.stderr.decode() if isinstance(error.stderr, bytes) else error.stderr
            parser.exit(1, f"Replay failed: {detail.strip()}\n")
        parser.exit(1, f"Replay failed: {error}\n")


if __name__ == "__main__":
    main()
