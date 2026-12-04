"""Black-box cross-investigation provenance control. Run with --engine /path/to/xfactor.py."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

QUESTION = "Qualify acquisition station Z7."
TRANSFER = "Can lead resistance bias a remote cryostat readout?"
UNRELATED = "Estimate mantle viscosity from postglacial rebound."
HOMONYM = "Can isotope ratios identify medieval lead smelting near Lake Erie?"
MODEL_ONLY = "Quantify vesicular basalt porosity."
MODEL_CLAIM = "Vesicular basalt porosity predicts calibration."
MODEL_SOURCE = "https://example.invalid/vesicular-basalt"
CHECKER = '''import hashlib
import json
from decimal import Decimal
from pathlib import Path
import sys

request = json.load(sys.stdin)
raw = Path("specimen.json").read_bytes()
specimen = json.loads(raw)
wires = specimen["measurement_wires"]
lead = Decimal(specimen["round_trip_resistance_ohm"]) if wires == 2 else Decimal(0)
error = lead / Decimal(specimen["sensitivity_ohm_per_c"])
if request["objective"] != "Qualify acquisition station Z7." or request["response"]["certificate"] != {"maximum_error_c": "0.25"}:
    raise ValueError("unexpected station or tolerance")
if error > Decimal("0.25"):
    check = {"status": "unresolved", "detail": f"Two-wire lead resistance contributes {error:.2f} C apparent temperature at the ice point."}
else:
    check = {"status": "partial", "detail": "Reference reading within tolerance.",
             "verified_claim": "The Pt100 channel passes its ice-point tolerance."}
if specimen["checker_reports_digests"]:
    # A laboratory wrapper can report its own real specimen digest for traceability.
    check["evidence_sha256"] = {"specimen.json": hashlib.sha256(raw).hexdigest()}
print(json.dumps(check))
'''


def exercise(engine, source_engine):
    def cli(*args, payload=None, runner=None):
        result = subprocess.run([sys.executable, "-B", str(runner or engine), *map(str, args)],
                                input=None if payload is None else json.dumps(payload),
                                capture_output=True, text=True, check=True)
        return json.loads(result.stdout) if result.stdout.lstrip().startswith(("{", "[")) else result.stdout

    def scenario(parent, name, registered, reported, correcting_registration=None):
        dir_ = parent / name
        dir_.mkdir()
        checker = dir_ / "checker.py"
        checker.write_text(CHECKER)
        source = dir_ / "calibration"
        config = dir_ / "config.json"
        cfg = {"verifier": [sys.executable, checker.name],
               "evidence_files": [checker.name, "specimen.json"] if registered else []}
        config.write_text(json.dumps(cfg))
        specimen = dir_ / "specimen.json"

        def write_wiring(wires):
            specimen.write_text(json.dumps({"measurement_wires": wires, "round_trip_resistance_ohm": "0.770",
                                            "sensitivity_ohm_per_c": "0.385", "checker_reports_digests": reported}))

        def query(name, goal, memory=True):
            run = dir_ / name
            cfg_path = dir_ / (name + ".json")
            cfg_path.write_text(json.dumps({"live_research": True, "memory": memory}))
            cli("start", goal, "--config", cfg_path, "--run", run)
            return run

        def evidence(run):
            packet = cli("next", run)
            related = [{"kind": item.get("kind", "lead"), "attempt": item["attempt"],
                        "recheck": item.get("recheck"), "statement": item["prior_claim"],
                        "scope": item["evidence"]["status"], "sources": item["sources"],
                        "locator_exists": Path(item["record"]).is_file()}
                       for item in packet["related"]]
            return {"related": related, "intake": packet["research_check"]["required"],
                    "status": cli("status", run)["status"]}

        write_wiring(4)
        cli("start", QUESTION, "--config", config, "--run", source, "--steps", "3", runner=source_engine)
        first = cli("next", source, runner=source_engine)
        accepted = cli("submit", source, "-", payload={"request_id": first["request_id"], "claim": MODEL_CLAIM,
                       "sources": [MODEL_SOURCE], "strategy": "Compute wiring error at zero Celsius.",
                       "certificate": {"maximum_error_c": "0.25"}, "next_action": "Check cabling."}, runner=source_engine)
        write_wiring(2)
        original_inputs = cfg["evidence_files"].copy()
        if correcting_registration is not None:
            cfg["evidence_files"] = [checker.name, specimen.name] if correcting_registration else []
            config.write_text(json.dumps(cfg))
            cli("equip", source, "--config", config, runner=source_engine)
        withdrawn = cli("recheck", source, runner=source_engine)
        transfer = query("cryostat", TRANSFER)
        result = {"registrations": [original_inputs, cfg["evidence_files"]],
                  "source_verdicts": [accepted["status"], withdrawn["status"]],
                  "corrected": evidence(transfer)}
        if name == "registered":
            result["unrelated"] = evidence(query("geodesy", UNRELATED))
            result["homonym"] = evidence(query("archaeology", HOMONYM))
            result["paint_waste"] = evidence(query("paint", "Can lead isotope ratios distinguish paint waste at archaeological sites?"))
            result["unchecked_model_terms"] = evidence(query("porosity", MODEL_ONLY))
            result["consumer_opt_out"] = evidence(query("private_instrument", TRANSFER, False))
            write_wiring(4)
            result["source_verdicts"].append(cli("recheck", source)["status"])
            result["restored_on_same_pending_receiver"] = evidence(transfer)
            write_wiring(2)
            result["source_verdicts"].append(cli("recheck", source)["status"])
            result["repeat_withdrawal"] = evidence(transfer)
            cfg["memory"] = False
            config.write_text(json.dumps(cfg))
            cli("equip", source, "--config", config)
            result["producer_opt_out_on_same_pending_receiver"] = evidence(transfer)
        return result

    with tempfile.TemporaryDirectory() as scratch:
        parent = Path(scratch)
        return {name: scenario(parent, name, registered, reported, correcting)
                for name, registered, reported, correcting in [
                    ("registered", True, False, None),
                    ("unregistered_with_checker_digests", False, True, None),
                    ("unregistered_without_digests", False, False, None),
                    ("original_registration_only", True, True, False),
                    ("correcting_registration_only", False, True, True),
                ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, default=Path(__file__).resolve().parents[2] / "xfactor.py")
    parser.add_argument("--source-engine", type=Path, help="Write the two historical source checks with an earlier checkout.")
    parser.add_argument("--check", action="store_true", help="Exit nonzero if any expected transfer or isolation control fails.")
    args = parser.parse_args()
    engine = args.engine.resolve()
    source_engine = (args.source_engine or engine).resolve()
    result = exercise(engine, source_engine)
    files = [engine, engine.parent / "integrations/prior_findings.py"]
    result["engine_sha256"] = {str(x.relative_to(engine.parent)): hashlib.sha256(x.read_bytes()).hexdigest()
                               for x in files}
    if source_engine != engine:
        result["source_engine_sha256"] = hashlib.sha256(source_engine.read_bytes()).hexdigest()
    reg = result["registered"]
    def located(item, position):
        return len(item["related"]) == 1 and all([
            item["related"][0]["kind"] == "withdrawn_finding",
            item["related"][0]["recheck"] == position,
            item["related"][0]["attempt"] == 1,
            item["related"][0]["scope"] == "unresolved",
            "2.00 C" in item["related"][0]["statement"],
            item["related"][0]["locator_exists"],
            not item["related"][0]["sources"],
        ])
    controls = {
        "new_question_requires_intake": all(v["intake"] == "intake" and v["status"] == "active"
                                            for v in reg.values() if isinstance(v, dict)),
        "source_verdict_sequence": reg["source_verdicts"] == ["partial", "unresolved", "partial", "unresolved"],
        "registered_transfer": located(reg["corrected"], 1),
        "second_reversal_locator": located(reg["repeat_withdrawal"], 3),
    }
    for key in ["unrelated", "homonym", "paint_waste", "consumer_opt_out", "unchecked_model_terms",
                "restored_on_same_pending_receiver", "producer_opt_out_on_same_pending_receiver"]:
        controls[key] = not reg[key]["related"]
    for key in ["unregistered_with_checker_digests", "unregistered_without_digests",
                "original_registration_only", "correcting_registration_only"]:
        controls[key] = not result[key]["corrected"]["related"]
    result["controls"] = controls
    print(json.dumps(result, indent=2))
    if args.check and not all(controls.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
