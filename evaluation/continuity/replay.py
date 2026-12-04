"""Fresh-process continuity control using only authored neutral integer-list fixtures."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

from fixture import BASE_CLAIM, FAILURE_NOTE, PRIVATE_RESPONSE, PRIVATE_RUBRIC, RAW_LOG, REJECTION

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = [sys.executable, str(ROOT / "xfactor.py")]
FIXTURE = HERE / "fixture.py"
OBJECTIVE = "Classify finite integer lists invariant under reversing their order."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="New local directory for retained control evidence")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=False)
    run = work / "run"
    config = work / "config.json"
    params = dict(workdir=str(work), evidence_root=str(HERE), evidence_files=["fixture.py"],
                  verifier=[sys.executable, str(FIXTURE), "check"], verifier_scope="claim", live_research=True,
                  capabilities={"experiment": {"argv": [sys.executable, str(FIXTURE), "experiment"],
                                               "description": "Safe finite-domain control"}})
    config.write_text(json.dumps(params))

    def command(program, *values, payload=None, succeeds=True):
        response = subprocess.run([*program, *map(str, values)], capture_output=True, text=True,
                                  input=json.dumps(payload) if payload is not None else "")
        if succeeds and response.returncode:
            raise AssertionError(response.stderr)
        return response

    def cli(*values, **kwargs):
        return json.loads(command(CORE, *values, **kwargs).stdout)

    def reply(**fields):
        packet = cli("next", run)
        answer = dict(request_id=packet["request_id"], strategy="Continue synthetic finite-case control",
                      claim="No broader classification is certified.", sources=[],
                      next_action="Choose another finite discriminating case.")
        answer.update(fields)
        return cli("submit", run, "-", payload=answer)

    started = time.monotonic()
    cli("start", OBJECTIVE, "--run", run, "--config", config, "--steps", 26)
    reply(research_check=dict(phase="intake", scope="Authored local control; no literature claim.", sources=[],
                             coverage={k: {"status": "not_applicable", "detail": "Neutral local process fixture."}
                                       for k in ("literature", "status", "overlap")}))
    reply(strategy="Check one reversible list", claim=BASE_CLAIM, certificate={"items": [1, 2, 1]})
    passes = [sys.executable, str(ROOT / "integrations" / "passes.py")]
    def practice(*values, payload=None):
        return json.loads(command(passes, "practice", run, *values, payload=payload).stdout)
    draft = practice("--start-local")
    quiz = practice("--exercise", "-", payload=dict(question_id=draft["question_id"],
        concept="Exact list reversal", intuition="Compare entries in mirrored positions.",
        question="Why is the checked list invariant?", rubric=PRIVATE_RUBRIC))
    practice("--answer", "-", payload=dict(question_id=quiz["question_id"],
                                          response=PRIVATE_RESPONSE, uncertain=True))
    assert PRIVATE_RESPONSE in json.dumps(practice("--handoff"))
    reply(strategy="Try a universal reversal argument", claim="Every integer list may be reversible.",
          certificate={"items": [1, 2, 4]}, next_action="Discard this rejected generalization.")
    reply(pathway_change=dict(to="moonshot", trigger="structural_bottleneck", evidence=[3],
                             rationale="The generalization failed on a concrete case.",
                             next_test="Try a decomposition by list positions."))
    for _ in range(5, 24):
        reply()
    reply(pathway_change=dict(to="focused", trigger="falsifiable_subclaim", evidence=[23],
                             rationale="A finite remaining case can distinguish the next route.",
                             next_test="Check a residual bounded list."))
    reply()
    packet = cli("next", run)
    report = command(CORE, "report", run).stdout
    assert BASE_CLAIM in json.dumps(packet)
    assert REJECTION in report

    params["model"] = [sys.executable, str(FIXTURE), "model"]
    config.write_text(json.dumps(params))
    cli("equip", run, "--config", config)
    pending = cli("next", run)
    stopped = command(CORE, "drive", run, succeeds=False)
    assert stopped.returncode != 0
    assert cli("status", run)["completed"] == 25
    assert cli("next", run) == pending
    command([sys.executable, str(ROOT / "research")], "--resume", run)
    calls = [json.loads(line) for line in (work / "calls.jsonl").read_text().splitlines()]
    assert len(calls) == 2 and calls[0] == calls[1]
    status = cli("status", run)
    assert status["status"] == "exhausted" and status["completed"] == 26
    report = command(CORE, "report", run).stdout
    assert FAILURE_NOTE in report
    cli("extend", run, 4)
    extended = cli("next", run)
    assert extended["objective"] == OBJECTIVE
    assert extended["remaining"] == 4 and extended["pathway"]["mode"] == "focused"
    assert FAILURE_NOTE in json.dumps(extended)
    # The fresh packet supplies the read interface and the earlier positive attempt.
    # Recover the forgotten negative route by searching scientific records, not run files.
    read_tool = extended["recorded_attempts"]["tool"]
    positive = next(item["attempt"] for item in extended["earlier_evidence_to_revalidate"]
                    if item["finding"] == BASE_CLAIM)
    def retrieve(query):
        return reply(tool_call={"name": read_tool, "input": query})["observation"]
    catalog = retrieve({"records_page": 1, "search": "universal reversal"})
    rejected = next(record["attempt"] for record in catalog["records"]
                    if record["recorded_status"] == "unresolved" and record["has_certificate"])
    old = json.loads(retrieve({"attempt": rejected, "page": 1, "record": "attempt"})["json_text"])
    assert old["effective_check"]["detail"] == REJECTION
    negative_certificate = json.loads(retrieve({"attempt": rejected, "page": 1,
                                              "record": "certificate"})["json_text"])
    positive_certificate = json.loads(retrieve({"attempt": positive, "page": 1,
                                              "record": "certificate"})["json_text"])
    assert negative_certificate == {"items": [1, 2, 4]}
    assert positive_certificate == {"items": [1, 2, 1]}
    assert cli("status", run)["completed"] == 30
    exports = report + json.dumps(extended) + json.dumps(calls) + command(CORE, "report", run).stdout
    assert all(marker not in exports for marker in (PRIVATE_RESPONSE, PRIVATE_RUBRIC, RAW_LOG))
    result = dict(control="synthetic fresh-process continuity", committed_attempts_before_recovery=26,
                  committed_attempts_including_recovery=30,
                  elapsed_seconds=round(time.monotonic() - started, 3),
                  old_scoped_finding_in_packet=True, old_rejection_in_report=True,
                  same_id_retry_calls=2, retry_packets_equal=True, retry_consumed_attempts=0,
                  failed_experiment_note_durable=True, exhausted_at_budget=True,
                  extended_remaining=4, pathway_after_extension="focused",
                  fresh_packet_history_reads=4, recovered_old_rejection_attempt=rejected,
                  recovered_certificates=[negative_certificate, positive_certificate],
                  private_practice_and_raw_logs_excluded=True,
                  limit="Numbered local control, not multi-day performance or mathematical discovery.")
    (work / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
