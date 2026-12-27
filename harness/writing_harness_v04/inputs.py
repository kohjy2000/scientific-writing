"""Resolve the author's shared claim map and one paragraph plan before any request."""
import re

from ..writing_harness_v01.checks import NUMBER, fields, require, strings, text


def mapping(value):
    require(type(value) is dict and all(re.fullmatch(r"[A-Za-z0-9_.-]+", text(k))
                                        for k in value), "invalid_mapping")
    return value


def values(source):
    return {row + "." + field: value for row, cells in source["rows"].items()
            for field, value in cells.items()}


def prepare(case):
    mode = case.get("mode")
    extra = {"full": "", "from_draft": " original", "review_only": " original revision"}
    require(type(mode) is str and mode in extra, "invalid_mode")
    fields(case, "mode original_side scientific_claims paragraph_plan" + extra[mode])
    graph, plan = case["scientific_claims"], case["paragraph_plan"]
    fields(graph, "high_level mid_level supporting_evidence")
    high, mid, sources = (mapping(graph[k]) for k in ("high_level", "mid_level", "supporting_evidence"))
    for statement in high.values():
        text(statement)
    for node in mid.values():
        fields(node, "claim parents evidence")
        text(node["claim"])
        parents = strings(node["parents"])
        require(parents and parents <= high.keys(), "missing_parent")
        links = mapping(node["evidence"])
        require(links and links.keys() <= sources.keys(), "missing_evidence")
        for relation in links.values():
            text(relation)
    for source in sources.values():
        fields(source, "source population unit finding rows citations basis status scope")
        for key in source.keys() - {"rows", "citations"}:
            text(source[key])
        require(strings(source["citations"]), "missing_citation")
        require(mapping(source["rows"]), "missing_rows")
        for row, cells in source["rows"].items():
            require("." not in row, "invalid_row")
            for field, value in mapping(cells).items():
                require("." not in field and NUMBER.fullmatch(text(value)), "invalid_measure")

    fields(plan, "id goal scope opening required_evidence optional_evidence preferred_order "
                 "reserved_for_next_paragraph keep")
    for key in ("id", "goal", "scope"):
        text(plan[key])
    required, optional = mapping(plan["required_evidence"]), mapping(plan["optional_evidence"])
    require(required and not required.keys() & optional.keys(), "conflicting_evidence")
    active = {**required, **optional}
    require(strings(plan["preferred_order"]) <= active.keys(), "invalid_preferred_order")
    reserved = mapping(plan["reserved_for_next_paragraph"])
    require(reserved.keys() <= mid.keys() and all(text(pid) != plan["id"] for pid in reserved.values()),
            "invalid_reservation")
    selected = set()
    for eid, use in active.items():
        fields(use, "claim instruction show")
        cid = text(use["claim"])
        text(use["instruction"])
        require(cid in mid and eid in mid[cid]["evidence"], "unlinked_evidence")
        require(cid not in reserved, "reserved_claim_in_paragraph")
        require(strings(use["show"]) <= values(sources[eid]).keys(), "unknown_display_value")
        selected.add(cid)
    openings = mapping(plan["opening"])
    require(openings, "missing_opening_requirements")
    for item in openings.values():
        fields(item, "claim evidence message show")
        eid, cid = text(item["evidence"]), text(item["claim"])
        text(item["message"])
        require(eid in required and required[eid]["claim"] == cid, "opening_evidence_mismatch")
        require(strings(item["show"]) <= set(required[eid]["show"]), "invalid_opening_display")

    # Keep all relevant parents. Adjacent claims carry boundaries, never their numbers.
    nodes = {cid: node for cid, node in mid.items() if cid in selected or cid in reserved}
    parents = {p for node in nodes.values() for p in node["parents"]}
    scope = {"high_level": {p: high[p] for p in sorted(parents)}, "mid_level": nodes,
             "supporting_evidence": {eid: sources[eid] for eid in active}}
    return scope, plan


def engine_case(case, graph, plan):
    """Private projection for v03's original gates. Never sent to a model."""
    required = plan["required_evidence"]
    active = {**required, **plan["optional_evidence"]}
    sources, claims = {}, {}
    all_numbers, must_numbers, all_cites, must_cites = set(), set(), set(), set()
    for eid, source in graph["supporting_evidence"].items():
        data = values(source)
        all_numbers.update(data.values())
        all_cites.update(source["citations"])
        if eid in required:
            must_numbers.update(data[k] for k in required[eid]["show"])
            must_cites.update(source["citations"])
        sources[eid] = {"kind": "claims", "locator": "; ".join(source["citations"]),
                        "evidence": source["finding"] + " " + " ".join(data.values())}
        claims[eid] = {"role": "required" if eid in required else "support",
                       "message": active[eid]["instruction"], "sources": [eid]}
    # The legacy single lead is the union of the opening's sources, never its first result.
    require("first_sentence" not in claims, "reserved_identifier")
    claims["first_sentence"] = {"role": "lead", "message": plan["goal"],
                                "sources": sorted({o["evidence"] for o in plan["opening"].values()})}
    brief = {"goal": plan["goal"], "claims": claims, "sources": sources, "keep": plan["keep"],
             "numbers": {"required": sorted(must_numbers), "optional": sorted(all_numbers - must_numbers)},
             "citations": {"required": sorted(must_cites), "optional": sorted(all_cites - must_cites)}}
    openings = {k: {"claim": "first_sentence", "message": item["message"]}
                for k, item in plan["opening"].items()}
    rest = {k: v for k, v in case.items() if k not in ("scientific_claims", "paragraph_plan")}
    return dict(rest, brief=brief, opening_requirements=openings)
