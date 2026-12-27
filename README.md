# Scientific Writing

Draft and edit biomedical manuscripts from an author's claims and the evidence behind them. The [writing skill](skills/scientific-writing/SKILL.md) provides editorial guidance. The optional [Python harness](harness/writing_harness_v04/) prepares separate drafting, revision and review requests for a single Results paragraph.

## Start with the skill

Copy the `skills/scientific-writing` directory into the skills folder of your writing environment. For a local Codex installation on macOS or Linux, the following commands preserve any existing installation.

```sh
git clone https://github.com/kohjy2000/scientific-writing.git
cd scientific-writing
mkdir -p "$HOME/.agents/skills"
if [ ! -e "$HOME/.agents/skills/scientific-writing" ] && [ ! -L "$HOME/.agents/skills/scientific-writing" ]; then
  cp -R skills/scientific-writing "$HOME/.agents/skills/"
fi
```

The skill can plan, draft, review, revise or integrate an existing manuscript. The author supplies the argument. Ask explicitly for a co-author perspective to explore additional interpretations separately.

**Example request using fictional evidence**

> Use $scientific-writing to draft one Results paragraph. Lead with the difference in symptom severity.
>
> - Main claim — Symptom severity differed between groups.
>   - Observation — Group A reported more severe symptoms than group B.
>   - Supporting analysis — Group A was older. The analysis record identifies this imbalance as the reason for adjusting for age. The difference persisted after adjustment.
> - Do not infer causality or invent effect estimates.

The order matters. A reader can understand the adjustment once the age difference is known. If the age imbalance had already been explained in the preceding paragraph, repeating it might interrupt the argument. [Worked example 4](skills/scientific-writing/references/editing-examples.md#4-give-an-additional-analysis-a-reason) shows both decisions.

| Guide | Use it to |
|---|---|
| [18 writing principles](skills/scientific-writing/references/writing-principles.md) | Separate factual requirements from choices about emphasis, organization and style. |
| [12 fictional editing cases](skills/scientific-writing/references/editing-examples.md) | Compare a revision with wording worth keeping and examine the limits of the evidence. |
| [Review guide](skills/scientific-writing/references/review.md) | Check the argument, measurements, comparators and citations from six perspectives. |

## Use the optional Results harness

The harness uses the bundled skill and the Python standard library. Run these commands from the repository root. They do not contact a model or write a manuscript.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m harness.writing_harness_v04 < tests/example.json
```

1. Start from the [synthetic input](tests/example.json). Link high-level claims to specific findings and evidence rows in `scientific_claims`. In `paragraph_plan`, specify what the opening must convey, required and optional evidence, preferred order and the boundary with the next paragraph.
2. Choose `full` for a draft, `from_draft` with an `original` for revision, or `review_only` with an `original` and a `revision` to compare two texts. Set `original_side` to `LEFT` or `RIGHT` privately. The caller controls placement.
3. For a `pending` request, give **only the returned prompt** to a model in a fresh context appropriate for the material. Append an object containing the returned `request_id`, a new `context_id` and the model's parsed JSON object as `answer` to the existing state's `replies`. Pass the updated state to the same command. Keep the original case unchanged.
4. The reviewer receives both passages and the same evidence without the writing guide or source labels. The code checks quoted passages, required placement, numbers and citations. It can request a single corrective revision. Inspect the final status and audit before accepting text. A held result needs human review.

The code cannot establish scientific accuracy, verify that two models were actually isolated, or determine whether a study's design supports a causal interpretation. The examples test software behavior with scripted replies. They do not measure improvements in writing quality.

Keep confidential material outside the checkout. Use only authorized environments for manuscript content. Authors remain responsible for claims, citations, final text and applicable disclosure requirements.
