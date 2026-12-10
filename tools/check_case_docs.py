"""Deterministic CI gate for CASE-LLM *.case.json models (U2 — task docs:check).

Verifies:
1. Active opening page is P0 (`activePageId == "page-0"`).
2. Every page has structured Markdown `pages[].description` with a Why/What
   (`Dlaczego` / `Co`) table and ZERO triple backticks (Mermaid fence safety).
3. Every page has a `note-guide-p<n>` canvas card (`type: "note"`, `role: "page-guide"`).
4. Every node has `attributes.description` following `Dlaczego: ... Co: ...`
   (or `Why: ... What: ...`).
5. Every `doc_ref` path exists on disk relative to repository root.
6. Graph hygiene on all pages: 0 Tarjan SCC dependency cycles, 0 empty groups,
   0 unlabeled flow edges.

Zero external dependencies (Python 3.11+ stdlib only) — runs identically locally
and in GitHub Actions CI.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FLOW_EDGE_TYPES = {"sync_arrow", "async_arrow", "thick_arrow"}


def tarjan_scc_cycles(node_ids: list[str], edges: list[tuple[str, str]]) -> list[list[str]]:
    """Return strongly connected components representing directed cycles."""
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    self_loops: set[str] = set()
    for src, dst in edges:
        if src in adj and dst in adj:
            adj[src].append(dst)
            if src == dst:
                self_loops.add(src)

    index = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycles: list[list[str]] = []

    def strongconnect(v: str) -> None:
        nonlocal index
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)

        for w in adj[v]:
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])

        if lowlink[v] == indices[v]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1 or (len(comp) == 1 and comp[0] in self_loops):
                cycles.append(sorted(comp))

    for nid in node_ids:
        if nid not in indices:
            strongconnect(nid)

    return cycles


def has_why_what(text: str) -> bool:
    t = text.strip()
    pl_ok = t.startswith("Dlaczego:") and " Co:" in t
    en_ok = t.startswith("Why:") and " What:" in t
    return pl_ok or en_ok


def check_case_file(
    case_path: Path,
    repo_root: Path,
    check_refs: bool = True,
    strict_structure: bool = False,
) -> list[str]:
    errors: list[str] = []
    if not case_path.exists():
        return [f"Missing CASE-LLM model file: {case_path}"]

    try:
        data = json.loads(case_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {case_path}: {exc}"]

    pages = data.get("pages")
    if not isinstance(pages, list) or not pages:
        return [f"{case_path}: missing non-empty 'pages' array"]

    active_page = data.get("activePageId")
    if active_page != "page-0":
        errors.append(
            f"activePageId must be 'page-0' (P0 opening guide), found {active_page!r}"
        )

    for pg in pages:
        pid = str(pg.get("id", "<unknown>"))
        pname = str(pg.get("name", pid))
        pdesc = str(pg.get("description", ""))
        nodes = pg.get("nodes", [])
        edges = pg.get("edges", [])

        # 1. Page description checks
        if not pdesc.strip():
            errors.append(f"[{pid} {pname}] missing pages[].description")
        else:
            if "```" in pdesc:
                errors.append(
                    f"[{pid} {pname}] pages[].description contains triple backticks "
                    "(breaks exported ## Diagram (Mermaid) fence)"
                )
            has_table = ("Dlaczego" in pdesc and "Co" in pdesc and "|---" in pdesc) or (
                "Why" in pdesc and "What" in pdesc and "|---" in pdesc
            )
            if not has_table:
                errors.append(
                    f"[{pid} {pname}] pages[].description missing Why/What (Dlaczego/Co) Markdown table"
                )

        # 2. Page guide note card check
        has_guide = any(
            n.get("type") == "note"
            and isinstance(n.get("attributes"), dict)
            and n["attributes"].get("role") == "page-guide"
            for n in nodes
        )
        if not has_guide:
            errors.append(f"[{pid} {pname}] missing page-guide note card (role='page-guide')")

        # 3. Node descriptions + doc_ref + group children tracking
        parent_ids: set[str] = set()
        graph_node_ids: list[str] = []
        for n in nodes:
            nid = str(n.get("id", "<unknown>"))
            ntype = str(n.get("type", ""))
            attrs = n.get("attributes") or {}
            if n.get("parentId"):
                parent_ids.add(str(n["parentId"]))
            if ntype not in {"note", "group"}:
                graph_node_ids.append(nid)

            ndesc = str(attrs.get("description", ""))
            if not ndesc.strip():
                errors.append(f"[{pid}] node '{nid}' has empty attributes.description")
            elif not has_why_what(ndesc):
                errors.append(
                    f"[{pid}] node '{nid}' attributes.description must follow "
                    "'Dlaczego: ... Co: ...' (or 'Why: ... What: ...')"
                )

            if check_refs and attrs.get("doc_ref"):
                for raw_ref in str(attrs["doc_ref"]).split(";"):
                    ref = raw_ref.strip()
                    if not ref:
                        continue
                    if not (repo_root / ref).exists():
                        errors.append(f"[{pid}] node '{nid}' broken doc_ref: {ref}")

        # 4. Empty groups
        for n in nodes:
            if n.get("type") == "group" and str(n.get("id")) not in parent_ids:
                errors.append(f"[{pid}] empty group '{n.get('id')}'")

        # 5. Cycles & unlabeled flow edges
        edge_pairs: list[tuple[str, str]] = []
        for e in edges:
            src = str(e.get("source", ""))
            dst = str(e.get("target", ""))
            edge_pairs.append((src, dst))
            rtype = str(e.get("relationType", ""))
            if rtype in FLOW_EDGE_TYPES and not str(e.get("label", "")).strip():
                errors.append(
                    f"[{pid}] unlabeled flow edge '{e.get('id')}' ({src} -> {dst}, {rtype})"
                )

        cycles = tarjan_scc_cycles(graph_node_ids, edge_pairs)
        for cyc in cycles:
            errors.append(f"[{pid}] Tarjan SCC dependency cycle: {' -> '.join(cyc)}")

    if strict_structure:
        codes: set[str] = set()
        for pg in pages:
            match = re.match(r"^(P\d)\b", str(pg.get("name", "")))
            if match:
                codes.add(match.group(1))
        missing = sorted({f"P{i}" for i in range(7)} - codes)
        if missing:
            errors.append(f"strict structure: missing pages {missing}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate CASE-LLM *.case.json documentation gate.")
    parser.add_argument(
        "case_file",
        nargs="?",
        default="docs/real-estate-agent/arch/real-estate-agent.case.json",
        help="Path to .case.json file (relative to repo root or absolute).",
    )
    parser.add_argument(
        "--repo-root",
        default=".",
        help="Repository root used to verify doc_ref paths.",
    )
    parser.add_argument(
        "--skip-doc-refs",
        action="store_true",
        help="Skip filesystem existence check for doc_ref attributes.",
    )
    parser.add_argument(
        "--strict-structure",
        action="store_true",
        help="Require the full P0-P6 page set (non-starter models).",
    )
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    case_path = Path(args.case_file)
    if not case_path.is_absolute():
        case_path = (repo_root / case_path).resolve()

    errors = check_case_file(
        case_path,
        repo_root,
        check_refs=not args.skip_doc_refs,
        strict_structure=args.strict_structure,
    )
    if errors:
        print(f"CASE-LLM docs:check FAILED ({len(errors)} issue(s)) for {case_path}:")
        for err in errors:
            print(f"  - {err}")
        return 1

    data = json.loads(case_path.read_text(encoding="utf-8"))
    pages = data.get("pages", [])
    total_nodes = sum(len(p.get("nodes", [])) for p in pages)
    print(
        f"CASE-LLM docs:check PASS: {case_path.name} "
        f"({len(pages)} pages, {total_nodes} nodes, activePageId={data.get('activePageId')}, "
        f"0 cycles, 0 broken doc_refs, 100% Why/What)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
