"""JSON stdin/stdout. Replay recorded replies without making network requests."""
from hashlib import sha256
import json
import sys

from ..writing_harness_v01.__main__ import Pending, encode, strict_object
from ..writing_harness_v01.checks import Hold, fields, require, text
from .workflow import run


def advance(state):
    audit = []
    try:
        fields(state, "case replies")
        case, replies = state["case"], state["replies"]
        require(type(case) is dict and type(replies) is list, "invalid_input")
        chain = sha256(encode(case).encode()).digest()
        contexts = set()

        def ask(stage, instruction, payload, skill=""):
            nonlocal chain
            prompt = "\n\n".join(part for part in (skill, instruction, "INPUT (JSON)\n" + encode(payload)) if part)
            request_id = sha256(chain + stage.encode() + b"\0" + prompt.encode()).hexdigest()
            if len(contexts) == len(replies):
                raise Pending({"status": "pending", "stage": stage, "request_id": request_id, "prompt": prompt})
            record = replies[len(contexts)]
            fields(record, "request_id context_id answer")
            require(record["request_id"] == request_id, "stale_or_reordered_reply")
            context = text(record["context_id"]).strip()
            require(context not in contexts, "reused_context")
            contexts.add(context)
            chain = sha256(bytes.fromhex(request_id) + encode(record).encode()).digest()
            require(type(record["answer"]) is dict, "invalid_answer")
            return record["answer"]

        result = run(case, ask, audit)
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
        print('{"status":"held","reason":"invalid_input_or_missing_resource"}')
        return 2
    return 2 if result["status"] == "held" else 0


if __name__ == "__main__":
    sys.exit(main())
