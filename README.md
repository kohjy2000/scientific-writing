# Scientific Writing · v1.1.2

Draft biomedical manuscripts from an author's claims, polish existing academic prose, or review a grant application. The [skill](skills/scientific-writing/SKILL.md) provides editorial guidance. An optional [Python harness](harness/writing_harness_v04/) prepares separate drafting, revision and review requests for a single Results paragraph.

| Your goal | Example request | What changes |
|---|---|---|
| Write or restructure a paper | “Use $scientific-writing to explain why we adjusted for age.” | The writer can organize evidence within the approved argument and identify missing support. |
| [Polish the language](skills/scientific-writing/references/language-editing.md) | “Polish this rebuttal in my voice. Keep the reviewer quotes, numbers and citations.” | The editor preserves paragraphs and meaning, improves phrasing and flags substantive issues separately. |
| [Review a funding proposal](skills/scientific-writing/references/proposal-editing.md) | “Review these Specific Aims for feasibility. Do not rewrite them.” | The reviewer checks what each aim will establish, the evidence behind it and the consequences if an earlier aim fails. |

## Start with the skill

For the skill alone, download [scientific-writing-v1.1.2.zip](https://github.com/kohjy2000/scientific-writing/releases/download/v1.1.2/scientific-writing-v1.1.2.zip) and extract the `scientific-writing` folder into your skills directory. The full repository includes the optional harness and tests.

Copy the `skills/scientific-writing` directory into the skills folder of your writing environment. For a local Codex installation on macOS or Linux, the following commands preserve any existing installation.

```sh
git clone https://github.com/kohjy2000/scientific-writing.git
cd scientific-writing
mkdir -p "$HOME/.agents/skills"
if [ ! -e "$HOME/.agents/skills/scientific-writing" ] && [ ! -L "$HOME/.agents/skills/scientific-writing" ]; then
  cp -R skills/scientific-writing "$HOME/.agents/skills/"
fi
```

For an existing installation, compare the folders first and preserve any local customizations before updating. The installed skill works without a second editing skill. Ask explicitly for a co-author perspective to explore additional interpretations separately.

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

## Polish a draft or proposal

When you ask for a language-only edit, the skill uses the 18 writing principles, 12 editing cases and review guide alongside the [language guide](skills/scientific-writing/references/language-editing.md). It preserves paragraph order and flags substantive issues separately. An author sample can guide tone, spelling and sentence rhythm.

For example, “The two readers were in agreement” can become “The two readers agreed.” If the next clause says a question “remains open,” switching to “remained open” could make the problem sound historical. [Case 2](skills/scientific-writing/references/editing-examples.md#2-explain-both-directions-of-a-relationship) shows when “Conversely” helps readers recognize a reversal. After splitting or joining sentences, the editor checks [which findings each citation supports](skills/scientific-writing/references/review.md#after-revising).

The optional local [preservation checker](skills/scientific-writing/scripts/check_polish.py) compares paragraph boundaries and recognized numbers, equations, references and citations in UTF-8 text. Separate paragraphs with blank lines. It reports where to look, without printing the input passages.

```sh
python3 skills/scientific-writing/scripts/check_polish.py original.txt revised.txt --protect "median delay"
```

Exit codes are 0 for no detected changes, 1 for differences requiring inspection and 2 for usage or file errors. Read both versions even after a clean result. For example, exchanging group names can reverse a finding while leaving every number in the same position.

For proposals, provide the specific funding call when available. The editor distinguishes preliminary findings, planned activities and long-term goals. NIH Specific Aims, NSF Project Summaries and Project Descriptions, fellowships and other applications have separate editorial checks. The applicable call governs required content.

## Use the optional Results harness

The harness uses the bundled skill and the Python standard library. Run these commands from the repository root. They do not contact a model or write a manuscript.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m harness.writing_harness_v04 < tests/example.json
```

1. Start from the [synthetic input](tests/example.json). Link high-level claims to specific findings and evidence rows in `scientific_claims`. In `paragraph_plan`, specify what the opening must convey, required and optional evidence, preferred order and the boundary with the next paragraph.
2. Choose `full` for a draft, `from_draft` with an `original` for revision, or `review_only` with an `original` and a `revision` to compare two texts. Set `original_side` to `LEFT` or `RIGHT` privately. The caller controls placement.
3. For a `pending` request, give **only the returned prompt** to a model in a fresh context appropriate for the material. Append an object containing the returned `request_id`, a new `context_id` and the model's parsed JSON object as `answer` to the existing state's `replies`. Pass the updated state to the same command. Keep the original case unchanged.
4. The revision stage includes the language guide's sentence checks. The reviewer receives both passages and the same evidence without the writing guide or source labels. The code checks quoted passages, required placement, numbers and citations. It can request a single corrective revision. Inspect the final status and audit before accepting text. A held result needs human review.

Use the skill directly for language-only or funding-proposal work. The harness can reorganize a Results paragraph during revision. It never runs a second polishing pass on selected prose.

The code cannot establish scientific accuracy, verify that two models were actually isolated, or determine whether a study's design supports a causal interpretation. The examples test software behavior with scripted replies. They do not measure improvements in writing quality.

Keep confidential material outside the checkout. Use only authorized environments for manuscript content. Authors remain responsible for claims, citations, final text and applicable disclosure requirements.

## Acknowledgments

The language and proposal editing guides draw on Academic Humanizer 0.3.3. See [attribution and license notice](skills/scientific-writing/THIRD_PARTY_NOTICES.md).
