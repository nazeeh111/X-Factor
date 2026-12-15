"""Run from this directory with python3 -IBS checks.py. No desk or engine launch."""
from pathlib import Path
import json
import resource
import sys
from time import perf_counter
start=perf_counter()

if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or not sys.flags.no_site:
    raise SystemExit("Use python3 -IBS with assertions enabled")
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bank import polygon,ID,HERE,A,B,validate,calculations,compare,read,module,run_files
from alternatives import minimum,absences
from measurement import checks


def review():
    app=validate()
    status=run_files()
    data=read(A/"catalogue.json")
    visible=read(B/"reader/evidence.json")
    reader=read(B/"reader/predictions.json")
    oracle=module(A/"oracle.py","oracle")
    public=module(HERE/"public.py","third")
    qm,rm,notes=compare(data,visible,reader,public.solve())
    stress=read(HERE/"stress.json")
    assert set(stress)==set(notes["reader_ambiguity_labels"])
    assert all(stress[q]["answer"] is None and not stress[q]["targets"] for q in ("Q35","Q62"))
    v=visible["records"]
    assert v["R68"]["assumptions"]=={"cap ruling":"lower"}
    assert v["R50"]["title"]==v["R68"]["title"]
    assert v["R50"]["assumptions"]=={"cap ruling":"higher"} and "Height 11" in v["R50"]["detail"]
    assert "90 strictly interior" in v["R20"]["claim"]
    a=stress["Q47"]
    assert a["targets"]==["R20","R50","R68"] and str(polygon(11,5,3,11)[1]+90)==a["answer"]
    assert all(stress[q]["answer"]!=reader[q]["answer"] for q in stress)
    rows={rm[a["id"]]:(r,a) for r in data["runs"] if r["share"] for a in r["attempts"]}
    return dict(packet=ID,author_controls=status,projection_match=True,
                independent_arithmetic=calculations(data,oracle),
                comparisons=notes,minimum=minimum(public,visible,oracle,rows),
                absences=absences(public,oracle,rows),
                instrument=checks(app,data,oracle,qm,rm))


def cpu(which):
    x=resource.getrusage(which)
    return round(x.ru_utime+x.ru_stime,6)


if __name__=="__main__":
    result=review()
    print(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2))
    print(json.dumps(dict(cpu_seconds=cpu(resource.RUSAGE_SELF),child_cpu_seconds=cpu(resource.RUSAGE_CHILDREN),
                          elapsed_seconds=round(perf_counter()-start,6),python=sys.version.split()[0])),file=sys.stderr)
