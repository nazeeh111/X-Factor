"""Compile a reviewed LaTeX manuscript from its portable source archive."""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ENGINES = ("pdflatex", "xelatex", "tectonic")
COMMANDS = {
    "input": ("", ".tex"), "include": (".tex",), "includegraphics": ("", ".pdf", ".png", ".jpg", ".jpeg"),
    "bibliography": (".bib",), "addbibresource": ("",), "bibliographystyle": (".bst",),
    "documentclass": (".cls",), "usepackage": (".sty",), "RequirePackage": (".sty",),
}
REFERENCE = re.compile(r"\\(" + "|".join(COMMANDS) + r")\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]+)\}")
UNRESOLVED = re.compile(r"(?:undefined (?:references|citations)|(?:Citation|Reference) [^\n]+ undefined"
                        r"|multiply.defined labels|Label\(s\) may have changed|Please \(re\)run Biber)", re.I)
PLACEHOLDER = re.compile(r"\\(?:todo|missingfigure)\b|\[(?:TODO|TBD|INSERT (?:CITATION|FIGURE|TITLE))\]", re.I)


def local_file(root, name):
    path = Path(name)
    if (path.is_absolute() or not path.parts or any(part.startswith(".") or
            not re.fullmatch(r"[\w+.=-]+", part, re.ASCII) for part in path.parts)):
        raise ValueError(f"Use a portable file name relative to the main document: {name}")
    file = root / path
    if file.resolve() != file:
        raise ValueError(f"Use a regular source file in the paper directory: {name}")
    return file


def read_sources(main, includes):
    root = main.parent.resolve()
    pending = [*includes, main.name]
    graphics = [""]
    files = {}
    while pending:
        name = pending.pop()
        name = str(Path(name))
        if name == main.with_suffix(".pdf").name or Path(name).suffix.lower() in {".log", ".aux", ".fls", ".blg", ".bcf"}:
            raise ValueError(f"Build output cannot be a manuscript input: {name}")
        if name in files:
            continue
        source = local_file(root, name)
        if not source.is_file():
            raise ValueError(f"Missing paper source: {name}")
        files[name] = source.read_bytes()
        if source.suffix.lower() not in {".tex", ".sty", ".cls"}:
            continue
        content = re.sub(r"(?<!\\)%[^\n]*", "", files[name].decode("utf-8"))
        if source.suffix.lower() == ".tex" and PLACEHOLDER.search(content):
            raise ValueError(f"Unresolved manuscript placeholder in {name}")
        for paths in re.findall(r"\\graphicspath\s*\{((?:\s*\{[^{}]*\}\s*)+)\}", content):
            graphics.extend(re.findall(r"\{([^{}]+)\}", paths))
        for command, argument in REFERENCE.findall(content):
            for field in argument.split(","):
                field = field.strip()
                if not field or "\\" in field or "#" in field:
                    continue  # Dynamic names can be supplied explicitly with --include.
                candidates = [str(Path(folder) / (field + suffix))
                              for folder in (graphics if command == "includegraphics" else [""])
                              for suffix in COMMANDS[command]]
                for candidate in candidates:
                    if local_file(root, candidate).is_file():
                        pending.append(candidate)
                        break
                else:
                    if command == "bibliography" and main.with_suffix(".bbl").is_file():
                        pending.append(main.with_suffix(".bbl").name)
    return files


def execute(args, build, env):
    result = subprocess.run(args, cwd=build, env=env, capture_output=True, text=True,
                            errors="replace", timeout=180)
    if result.returncode:
        raise ValueError(f"{Path(args[0]).name} failed\n" + (result.stdout + result.stderr)[-2400:])
    return result.stdout + result.stderr


def compile_source(build, main, engine):
    job = Path(main).stem
    env = {k: v for k, v in os.environ.items() if k not in {
        "TEXINPUTS", "BIBINPUTS", "BSTINPUTS", "TEXMFOUTPUT", "LUAINPUTS"}}
    env.update(openin_any="p", openout_any="p", TEXMFHOME=str(build / ".empty"),
               TEXMFLOCAL=str(build / ".empty"), SOURCE_DATE_EPOCH="946684800")
    log = build / (job + ".log")
    if engine == "tectonic":
        output = execute([engine, "--untrusted", "--keep-logs", "--makefile-rules", ".inputs", main], build, env)
        deps = (build / ".inputs").read_text().replace("\\\n", " ").split(" : ", 1)[1]
        if any(not (build / name).resolve().is_relative_to(build) for name in shlex.split(deps)):
            raise ValueError("Manuscript uses an input outside the source archive")
        if "errors were issued by BibTeX" in output:
            raise ValueError("BibTeX reported errors; check the bibliography and style files")
    else:
        tex = [engine, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-recorder", main]
        execute(tex, build, env)
        aux = (build / (job + ".aux")).read_text(errors="replace")
        if (build / (job + ".bcf")).exists() and not (build / (job + ".bbl")).exists():
            execute(["biber", job], build, env)
        elif "\\bibdata{" in aux and not (build / (job + ".bbl")).exists():
            execute(["bibtex", job], build, env)
        for _ in range(4):
            execute(tex, build, env)
            if not UNRESOLVED.search(log.read_text(errors="replace")):
                break
        roots = [build]
        for variable in ("TEXMFDIST", "TEXMFSYSVAR", "TEXMFSYSCONFIG"):
            value = execute(["kpsewhich", "-var-value=" + variable], build, env).strip()
            if value:
                roots.append(Path(value).resolve())
        configuration = {Path(name).resolve() for name in
                         execute(["kpsewhich", "--all", "texmf.cnf"], build, env).splitlines()}
        for row in (build / (job + ".fls")).read_text(errors="replace").splitlines():
            if row.startswith("INPUT "):
                file = (build / row[6:]).resolve()
                if file not in configuration and not any(file.is_relative_to(root) for root in roots):
                    raise ValueError(f"Manuscript uses an input outside its archive or TeX distribution: {file}")
    final_log = log.read_text(errors="replace")
    problem = UNRESOLVED.search(final_log)
    if problem:
        raise ValueError("Unresolved manuscript reference or label: " + problem.group())
    pdf = build / (job + ".pdf")
    if not pdf.is_file() or not pdf.read_bytes().startswith(b"%PDF-"):
        raise ValueError("The TeX processor produced no PDF")
    return pdf


def package(main, out, includes=(), engine=None):
    if main.suffix != ".tex" or not main.is_file():
        raise ValueError("Choose the main .tex file")
    if out.exists() or out.is_symlink():
        raise ValueError(f"Choose a new output directory: {out}")
    engine = engine or next((cmd for cmd in ENGINES if shutil.which(cmd)), None)
    if engine not in ENGINES or not shutil.which(engine):
        raise ValueError("Install a supported TeX processor or choose one with --engine")
    files = read_sources(main, includes)
    out = out.resolve()
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        stage = Path(work) / "delivery"
        stage.mkdir()
        with ZipFile(stage / "source.zip", "w") as archive:
            for name in sorted(files):
                entry = ZipInfo(name)
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, files[name], compress_type=ZIP_DEFLATED)
        build = (Path(work) / "build").resolve()
        with ZipFile(stage / "source.zip") as archive:
            archive.extractall(build)
        pdf = compile_source(build, main.name, engine)
        shutil.copyfile(pdf, stage / "paper.pdf")
        # Reserve the name exclusively even if another build finished while TeX ran.
        out.mkdir()
        try:
            stage.replace(out)
        except OSError:
            out.rmdir()
            raise
    return dict(pdf=str(out / "paper.pdf"), source=str(out / "source.zip"), engine=engine, files=sorted(files))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path, help="Main .tex file")
    parser.add_argument("--out", type=Path, required=True, help="New delivery directory in an existing parent")
    parser.add_argument("--include", action="append", default=[], metavar="FILE", help="Additional project-relative source")
    parser.add_argument("--engine", choices=ENGINES)
    args = parser.parse_args()
    try:
        result = package(args.main, args.out, args.include, args.engine)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
