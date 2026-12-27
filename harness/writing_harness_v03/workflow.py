"""Reader checks over the unchanged v02 decision and correction policy."""
from ..writing_harness_v01.checks import fields, paragraph, require, text
from ..writing_harness_v01.workflow import SKILL
from ..writing_harness_v02 import workflow as v02


PURPOSE = """Before writing, identify what the reader must understand by the end,
which supported premise they need first, and what belongs in the next paragraph.
Do this silently. Use only the linked evidence. Only claims sources supply numbers.
Context can explain a relationship but never makes an optional fact mandatory.
Leave unestablished links unstated. Return only the requested JSON."""

EDIT = """Read the paragraph once as a new reader. Where would you have to
reconstruct a connection, a comparison, or the reason for a step? Check the
supplied evidence before changing the text. Restore a needed link only where
the sources support it. Read the opening and ending together before cutting.
Apply the relevant review questions below silently, within this paragraph.
The brief controls scope. Never consult outside sources or report checks
you could not perform. Leave clear prose intact. Return only the requested JSON."""

READER = """Read each paragraph as if the planning notes were unavailable to
its reader. Can the reader recover the point, the connection between steps,
what was observed and the population? Check the first and last sentences
together. Use the supplied sources to check any implied relationship. Reward
clarity in proportion to the importance of the detail. Optional context may
be omitted. Do not reward extra detail by itself.

Also return a fourth top-level field, shared_gap. If the two texts have no
meaningful gap in common, use null. Otherwise use an object with kind
(science, intent or optional) and reason (briefly explain in English what
both texts leave unclear and why it matters). A shared scientific error
or explicit author-requirement violation must fail the corresponding gate in
both reports. A shared optional concern alone must never fail a gate.
Give only the single most important shared issue. Do not propose a rewrite."""


def review_sections():
    source = (SKILL / "references/review.md").read_text(encoding="utf-8")
    start = "## Check for missing reasoning before cutting"
    _, found, rest = source.partition(start)
    body, end, _ = rest.partition("## Stress tests for ambiguous passages")
    require(found and end and "## Six perspectives" in body and "## Evidence checks" in body,
            "missing_review_sections")
    return start + body.rstrip()


def run(case, ask, audit):
    # An existing draft is an input. Never manufacture a new model receipt for it.
    original = None
    if case.get("mode") == "from_draft":
        fields(case, "mode brief opening_requirements original_side original")
        case = dict(case, mode="full")
        original = paragraph(case.pop("original"))
    gaps = []

    def request(stage, instruction, payload, skill=""):
        if stage == "draft":
            if original is not None:
                return {"paragraph": original}
            return ask(stage, instruction + "\n\n" + PURPOSE, payload, skill)
        if stage == "revise":
            return ask(stage, instruction + "\n\n" + EDIT + "\n\n" + review_sections(),
                       payload, skill)
        if stage != "verify":
            return ask(stage, instruction, payload, skill)
        # Keep the review blind to the writer's instructions, examples and identity.
        result = ask(stage, instruction + "\n\n" + READER, payload)
        fields(result, "LEFT RIGHT preference shared_gap")
        gap = result["shared_gap"]
        if gap is not None:
            fields(gap, "kind reason")
            kind = gap["kind"]
            require(kind in ("science", "intent", "optional"), "invalid_gap")
            text(gap["reason"])
            if kind != "optional":
                for side in v02.SIDES:
                    fields(result[side], "science intent claims opening")
                    fields(result[side][kind], "pass reason")
                    require(result[side][kind]["pass"] is False, "inconsistent_shared_failure")
        gaps.append(gap)
        return {k: result[k] for k in ("LEFT", "RIGHT", "preference")}

    try:
        return v02.run(case, request, audit)
    finally:
        for decision, gap in zip(audit, gaps):
            decision["shared_gap"] = gap
