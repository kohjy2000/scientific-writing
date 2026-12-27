"""Input contract and deterministic checks for a single Results paragraph."""
from collections import Counter
import re


class Hold(Exception):
    """Stop without releasing proposed text. Only emit stable, non-content error codes."""


def require(ok, code):
    if not ok:
        raise Hold(code)


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()), "unexpected_fields")


def text(value):
    require(type(value) is str and value.strip() and "\0" not in value, "invalid_text")
    return value


def paragraph(value):
    require(len(text(value).splitlines()) == 1 and value == value.strip(), "paragraph_boundary")
    return value


def strings(items):
    require(type(items) is list, "expected_list")
    result = {text(item) for item in items}
    require(len(items) == len(result), "duplicate_item")
    return result


# Exact display forms. A reference group such as Fig. 2a,b is one literal.
CITE = re.compile(
    r"\b(?i:(?:(?:Supplementary|Supp\.?)\s+)?(?:Fig(?:ure)?s?\.?|Tables?\.?))\s*"
    r"[A-Z]?\d+[a-z]?\b(?:\s*(?:,(?:\s*and\b)?|[\-–]|\band\b)\s*"
    r"(?!a\s+\w)(?:[A-Z]?\d+)?[a-z]\b)*"
)
NUMBER = re.compile(r"(?<!\w)[−+-]?\d+(?:,\d{3})*(?:\.\d+)?%?(?!\w)")


def validate_brief(brief):
    fields(brief, "goal claims sources numbers citations keep")
    text(brief["goal"])
    sources = brief["sources"]
    claims = brief["claims"]
    require(type(sources) is dict and type(claims) is dict, "invalid_graph")
    backed = {"numbers": set(), "citations": set()}
    for key, source in sources.items():
        text(key)
        fields(source, "kind locator evidence")
        require(source["kind"] in ("claims", "context"), "unknown_source_kind")
        text(source["locator"])
        text(source["evidence"])
        if source["kind"] == "claims":
            backed["numbers"].update(literals(source["evidence"])["numbers"])
        for value in (source["locator"], source["evidence"]):
            backed["citations"].update(CITE.findall(value))
    used = set()
    for key, claim in claims.items():
        text(key)
        fields(claim, "role message sources")
        require(claim["role"] in ("lead", "required", "support"), "unknown_claim_role")
        text(claim["message"])
        links = strings(claim["sources"])
        require(links and links <= sources.keys(), "unlinked_claim")
        require(any(sources[i]["kind"] == "claims" for i in links), "missing_claim_source")
        used.update(links)
    require(used == sources.keys(), "unlinked_source")
    require(sum(c["role"] == "lead" for c in claims.values()) == 1, "need_one_lead")
    for name, pattern in (("numbers", NUMBER), ("citations", CITE)):
        rules = brief[name]
        fields(rules, "required optional")
        required, optional = strings(rules["required"]), strings(rules["optional"])
        require(not required & optional, "conflicting_literal")
        require(all(pattern.fullmatch(v) for v in required | optional), "unsupported_literal")
        require((required | optional) <= backed[name], "unsupported_" + name)
    strings(brief["keep"])


def literals(body):
    return {"numbers": Counter(NUMBER.findall(CITE.sub(" ", body))),
            "citations": Counter(CITE.findall(body))}


def check_text(brief, body, original=None, *, complete=False):
    """A known omission can be repaired. New losses are blocked even before merging."""
    seen = literals(paragraph(body))
    prior = literals(original) if original is not None else {}
    for key, values in seen.items():
        rules = brief[key]
        required = set(rules["required"])
        require(set(values) <= required | set(rules["optional"]), "unlisted_" + key)
        if complete:
            require(required <= values.keys(), "missing_" + key)
        require(not (prior.get(key, Counter()) - values), "lost_" + key)
    for item in brief["keep"]:
        if complete or (original is not None and item in original):
            require(item in body, "lost_protected_wording")


def anchor(original, quote):
    """Use exact text, including spaces. Repeated or overlapping matches are ambiguous."""
    start = original.find(text(quote))
    require(start >= 0 and original.find(quote, start + 1) < 0, "ambiguous_anchor")
    require(quote != original, "whole_paragraph_edit")
    return start, start + len(quote)


def compose(original, changes):
    """All offsets point into the unchanged original. Never resolve a conflict by order."""
    out, cursor = [], 0
    for start, end, replacement in sorted(changes):
        require(start >= cursor, "overlapping_edits")
        out.extend((original[cursor:start], replacement))
        cursor = end
    return "".join(out) + original[cursor:]


def verify_final(brief, body, review):
    fields(review, "support opening accurate author_intent coherent natural")
    required = {i for i, c in brief["claims"].items() if c["role"] != "support"}
    quotes = review["support"]
    require(type(quotes) is dict and quotes.keys() == required, "incomplete_claim_review")
    for key, quote in quotes.items():
        require(quote is not None, "missing_claim")
        require(text(quote) in body, "unlocated_claim")
        if brief["claims"][key]["role"] == "lead":
            require(body.startswith(quote), "lead_not_at_opening")
    for key in ("opening", "accurate", "author_intent", "coherent", "natural"):
        require(review[key] is True, "failed_final_" + key)
