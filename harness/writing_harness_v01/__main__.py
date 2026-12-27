"""JSON in, one private request or a terminal decision out. No model or file writes."""
from hashlib import sha256
import json
import sys

from .checks import Hold, fields, require, text
from .workflow import COMMON, run


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":"))


def strict_object(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj), "duplicate_field")
    return obj


class Pending(Exception):
    """The caller must run exactly this prompt in a fresh context before continuing."""


def advance(state):
    """Replay fixed prior replies locally. Do not send the transcript to any reviewer."""
    audit = []
    try:
        fields(state, "case replies")
        replies = state["replies"]
        require(type(replies) is list, "invalid_transcript")
        chain = sha256(encode(state["case"]).encode()).digest()
        contexts = set()

        def ask(stage, instruction, payload, skill=""):
            nonlocal chain
            prompt = "\n\n".join(part for part in (
                skill, COMMON, instruction, "INPUT (JSON)\n" + encode(payload)) if part)
            rid = sha256(chain + stage.encode() + b"\0" + prompt.encode()).hexdigest()
            if len(contexts) == len(replies):
                raise Pending({"status": "pending", "stage": stage, "request_id": rid,
                               "prompt": prompt})
            record = replies[len(contexts)]
            fields(record, "request_id context_id answer")
            require(record["request_id"] == rid, "stale_or_reordered_reply")
            context = text(record["context_id"]).strip()
            require(context not in contexts, "reused_context")
            contexts.add(context)
            chain = sha256(bytes.fromhex(rid) + encode(record).encode()).digest()
            answer = record["answer"]
            require(type(answer) is dict, "invalid_answer")
            require("hold" not in answer, "evidence_or_scope_conflict")
            return answer

        result = run(state["case"], ask, audit)
        require(len(contexts) == len(replies), "excess_replies")
        return result
    except Pending as wait:
        return wait.args[0]
    except Hold as error:
        return {"status": "held", "reason": str(error), "audit": audit}


def main():
    try:
        state = json.load(sys.stdin, object_pairs_hook=strict_object)
        result = advance(state)
        sys.stdout.buffer.write(encode(result).encode("utf-8") + b"\n")
    except (OSError, ValueError, RecursionError, Hold):
        # Avoid tracebacks containing private input fragments.
        print('{"status":"held","reason":"invalid_input_or_missing_resource"}')
        return 2
    return 2 if result["status"] == "held" else 0


if __name__ == "__main__":
    sys.exit(main())
