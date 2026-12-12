"""Find exact aliases in an explicitly trusted directory of project problem cards."""
from pathlib import Path


def lookup(directory, objective):
    # Configuration and card loads obey the same JSON rules as direct input.
    from xfactor import read
    needle = objective.strip().casefold().rstrip("/")
    hits = []
    for path in sorted(directory.glob("*.json")):
        card = read(path)
        if not isinstance(card, dict) or "names" not in card:
            continue
        if needle in {s.strip().casefold().rstrip("/") for s in card["names"]}:
            hits.append((path, card))
    if len(hits) > 1:
        raise ValueError("Ambiguous catalog match: " + ", ".join(str(p) for p,_ in hits))
    if not hits:
        return None
    path, card = hits[0]
    result = {"brief":card["brief"], "sources":card.get("sources", []), "catalog_source":str(path.resolve())}
    if "config" in card:
        cfg = (path.parent / card["config"]).resolve()
        other = read(cfg)
        result = {**other, **result, "sources":result["sources"]+other.get("sources", []),
                  "workdir":str((cfg.parent / other.get("workdir", ".")).resolve())}
    return result

def bundled_cube_checker(config):
    """Signature of the automatically equipped checker in older launcher configurations."""
    root = config.get("evidence_root")
    files = config.get("evidence_files")
    verifier = config.get("verifier")
    return bool(isinstance(root, str)
                and files == ["integrations/three_cubes.py"]
                and isinstance(verifier, list) and len(verifier) == 2
                and verifier[1] == str(Path(root) / files[0])
                and config.get("reuse_verified") is True)


def inherited_checker(config):
    """Recognize the bundled fallback once injected into a card without a checker."""
    return bool(config.get("catalog_source") and bundled_cube_checker(config)
                and ("workdir" not in config or
                     ("prompt_model" in config and "prompt_workdir" not in config)))
