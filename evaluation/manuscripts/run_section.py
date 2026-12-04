#!/usr/bin/env python3
"""Run pinned PaperOrchestra's section writer across a native model handoff."""
import argparse
import ast
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from types import ModuleType, SimpleNamespace
from typing import Any, Callable, Dict, Optional


UPSTREAM_COMMIT = "290527df7be696e772d2adff1ee257cfe2224bc5"
HERE = Path(__file__).resolve().parent
UPSTREAM_SHA256 = {
    "methods/agents/section_writing_agent.py": "747e150ee450a7ad6a9d50b6f4a31e20e643609d619e1183de7d28e83a6f015e",
    "methods/prompts/section_writing_agent.py": "e222611a6f57708fe8a1b8fbee73ddcc5318eac774cd46f03478118345d3a383",
    "utils/prompt_utils.py": "72b19f8adda3b870bc797c30e1260331ce5e429c346e39b05a0ad932b858df9e",
    "utils/gemini_utils.py": "6728c338d7a480740f72ad69ef9b65194b8814569402a4b557f28292ef0321be",
    "utils/llm_backend_utils.py": "c7c44033a10e2f0271c1d13d24344b3b344361fe3ae34e660445b387ad25a0fd",
    "utils/openai_utils.py": "715ba406bacf3aed981fe488828ea9cbc255486ff9ecf038cf4fe01565cce58a",
}
INPUT_FILES = {
    "outline_path": "outline.json",
    "template_path": "template.tex",
    "idea_path": "idea.md",
    "experimental_log_path": "experimental_log.md",
    "citation_map_path": "citation_map.json",
    "figures_info_path": "figures/info.json",
    "guidelines_path": "conference_guidelines.md",
}


class RequestCaptured(BaseException):
    """Yield at the SDK boundary without entering upstream API retry logic."""


class TransportError(BaseException):
    """Report transport failure without invoking upstream network retries."""


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_upstream_functions(path, names, namespace):
    """Load exact functions without executing SDK clients' module setup."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in functions} != set(names):
        raise ValueError(f"Expected upstream functions {names} in {path}")
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def load_upstream_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_agent(upstream, create):
    sys.dont_write_bytecode = True
    load_upstream_module("utils.prompt_utils", upstream / "utils/prompt_utils.py")
    load_upstream_module(
        "methods.prompts.section_writing_agent", upstream / "methods/prompts/section_writing_agent.py"
    )
    parser_module = ModuleType("utils.gemini_utils")
    # This module exposes only the parser imported by the official section writer.
    parser_module.parse_gemini_latex_results = load_upstream_functions(
        upstream / "utils/gemini_utils.py", ["parse_gemini_latex_results"], {"re": re}
    )["parse_gemini_latex_results"]
    sys.modules[parser_module.__name__] = parser_module

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    openai_transport = load_upstream_functions(
        upstream / "utils/openai_utils.py",
        ["parse_openai_json_results", "call_openai_models_with_content"],
        {"re": re, "json": json, "time": time, "Any": Any, "get_openai_client": lambda: client},
    )
    backend_module = ModuleType("utils.llm_backend_utils")
    backend_module.call_llm_with_images = load_upstream_functions(
        upstream / "utils/llm_backend_utils.py",
        ["identity_parse", "get_llm_parser", "call_llm_with_images"],
        {
            "Any": Any,
            "Callable": Callable,
            "Dict": Dict,
            "Optional": Optional,
            "parse_openai_json_results": openai_transport["parse_openai_json_results"],
            "call_openai_models_with_content": openai_transport["call_openai_models_with_content"],
        },
    )["call_llm_with_images"]
    sys.modules[backend_module.__name__] = backend_module
    agent_module = load_upstream_module(
        "methods.agents.section_writing_agent", upstream / "methods/agents/section_writing_agent.py"
    )
    return agent_module.SectionWritingAgent


def run(args):
    upstream = args.upstream.resolve()
    packet = args.packet.resolve()
    run_dir = args.run_dir.resolve()
    request_path = run_dir / "request.json"
    response_path = run_dir / "response.txt"
    if bool(args.model_command) != (args.mode == "execute"):
        raise ValueError("Supply --model-command only with execute mode.")
    for name, expected in UPSTREAM_SHA256.items():
        if sha256(upstream / name) != expected:
            raise ValueError(f"Upstream SHA-256 mismatch for {name} at {UPSTREAM_COMMIT}.")
    raw_response = None
    saved = None
    if args.mode == "complete":
        saved = json.loads(request_path.read_text(encoding="utf-8"))
        raw_response = response_path.read_bytes().decode("utf-8")
        if not raw_response.strip():
            raise ValueError("response.txt must contain the fresh host model's verbatim answer")
    if json.loads((packet / INPUT_FILES["figures_info_path"]).read_text(encoding="utf-8")) != []:
        raise ValueError("This native transport supports a figure-free packet only. Set figures/info.json to [].")
    if not args.model.startswith("gpt"):
        raise ValueError("Use the native GPT model label so the official GPT dispatcher path applies.")

    input_names = list(INPUT_FILES.values())
    if (packet / "references.bib").is_file():
        input_names.append("references.bib")
    manifest = {
        "upstream_commit": UPSTREAM_COMMIT,
        "upstream_sha256": UPSTREAM_SHA256,
        "packet_sha256": {name: sha256(packet / name) for name in input_names},
    }
    transport_calls = 0

    def create(**sdk_request):
        nonlocal transport_calls, raw_response
        transport_calls += 1
        if transport_calls != 1:
            raise TransportError("Expected a single logical PaperOrchestra drafting turn.")
        request = {**manifest, "sdk_request": sdk_request}
        if args.mode == "complete":
            if request != saved:
                raise TransportError("Upstream files, packet, or SDK request changed after capture.")
        else:
            run_dir.mkdir(parents=True, exist_ok=True)
            if request_path.exists():
                raise TransportError("Request already exists. Use a fresh run directory for a new case.")
            write_json(request_path, request)
            if args.mode == "capture":
                raise RequestCaptured
            try:
                completed = subprocess.run(
                    args.model_command,
                    input=json.dumps(sdk_request, ensure_ascii=False).encode("utf-8"),
                    stdout=subprocess.PIPE,
                    check=True,
                )
                raw_response = completed.stdout.decode("utf-8")
            except (OSError, subprocess.CalledProcessError, UnicodeDecodeError) as error:
                raise TransportError(f"Model command failed: {error}") from None
            if not raw_response.strip():
                raise TransportError("The model command returned an empty response.")
            response_path.write_bytes(completed.stdout)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=raw_response))]
        )

    agent_class = load_agent(upstream, create)
    agent = agent_class(
        **{param: str(packet / name) for param, name in INPUT_FILES.items()},
        model_name=args.model,
    )
    output = run_dir / "draft.tex"
    try:
        result = agent.run(output_path=str(output))
    except RequestCaptured:
        print(f"Native model input captured in {request_path}")
        return
    except TransportError as error:
        raise ValueError(str(error)) from None
    if transport_calls != 1 or not output.is_file() or output.read_text(encoding="utf-8") != result:
        raise ValueError(f"PaperOrchestra did not write a parsed output: {result}")
    write_json(
        run_dir / "receipt.json",
        {
            "upstream_entrypoint": "methods.agents.section_writing_agent.SectionWritingAgent.run",
            "transport": "native host response handed across the upstream OpenAI SDK boundary",
            "logical_model_requests": transport_calls,
            "request_sha256": sha256(request_path),
            "response_sha256": sha256(response_path),
            "draft_sha256": sha256(output),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["capture", "complete", "execute"])
    parser.add_argument("packet", type=Path)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--upstream", type=Path, default=HERE.parent / "upstream")
    parser.add_argument("--model", required=True)
    parser.add_argument(
        "--model-command", nargs=argparse.REMAINDER,
        help="Final argument in execute mode. Command reads SDK request JSON on stdin and writes raw text on stdout.",
    )
    try:
        run(parser.parse_args())
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
