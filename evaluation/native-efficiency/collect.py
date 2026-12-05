"""Summarize workflow-created files in an arm's working directory."""
import argparse
import hashlib
import json
from pathlib import Path


def summarize(root):
    files = []
    statuses = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or rel.parts[0] in {"delivery", "inputs", "dispatch.json", "receipt.json"}:
            continue
        if "__pycache__" in rel.parts or path.suffix == ".pyc":
            continue
        files.append({"name":rel.as_posix(),"bytes":path.stat().st_size,
                      "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
        if path.name == "state.json":
            try:
                data = json.loads(path.read_text())
            except (UnicodeError,ValueError):
                continue
            if isinstance(data,dict) and "status" in data:
                statuses.append({"state":rel.as_posix(),"status":data["status"]})
    return {"files":files,"file_count":len(files),"bytes":sum(x["bytes"] for x in files),
            "states":statuses}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path)
    print(json.dumps(summarize(parser.parse_args().project),indent=2))
