"""Materialize the experimental generator as edits against the archived proof code."""
from pathlib import Path
import hashlib

def change(text, a, b):
    if text.count(a)!=1:
        raise ValueError(a)
    return text.replace(a,b)


def alternative(text):
    body = change(text, "CMAX = 13", "CMAX = 14")
    body = change(body,"26 and 35","26 and 36")
    body = change(body,"time_splits < 100000","time_splits < 1000000")
    body = change(body,"struct Solver {", "struct Solver {\n    int early_limit=0;")
    body = change(body,"int op=-1, cut=-1;", "// If set, reuse the earlier chosen cut.")
    body = change(body,"if (timed < 100 && time_splits < 1000000 && time_split(b, op, cut))",
                  "if (timed < 100 && time_splits < 1000000 && (op >= 0 || time_split(b, op, cut)))")
    body = change(body,"for (int i = 0; i < CMAX; ++i) {", """int op=-1, cut=-1;
        for (int i = 0; i < CMAX; ++i) {
            if (i==2 && !timed && early_limit) {
                int gap = bound;
                for (int cost : b.lo) gap -= cost;
                if (gap <= early_limit && time_split(b,op,cut)) break;
            }""")
    if body.count("search(b, bound, depth+1);")!=2:raise ValueError("unexpected cost branches")
    body=body.replace("search(b, bound, depth+1);","search(b, bound, depth+1,timed);")
    body = change(body,"argc == 3 || argc == 4","argc == 5")
    body = change(body,"[tree-file]","tree-file early-limit")
    body = change(body,"if (argc == 4) {","{")
    body = change(body,"Solver solver(input, cap);", """Solver solver(input, cap);
        solver.early_limit=stoi(argv[4], &end);
        require(end==string(argv[4]).size() && 0<=solver.early_limit &&
                solver.early_limit<=4, "Invalid early limit");""")
    return body


if __name__ == "__main__":
    for filename,checksum in [
        ("bound.cpp","22b995a4ed31c33f783627058a1cfc8292363e5aba1fc0a4caa3ac3c6b43c77a"),
        ("check.cpp","1a2fd03a2dd8f4227875dd47c860f856bc892c370991601dd87581023168bb97")]:
        source=Path(filename).read_bytes()
        if hashlib.sha256(source).hexdigest()!=checksum:raise ValueError(filename)
        text=source.decode()
        out=alternative(text) if filename=="bound.cpp" else change(text,"b<=35","b<=36")
        Path("trial-"+filename).write_text(out)
