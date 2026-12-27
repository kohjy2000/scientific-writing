# Language editing

Use this guide for an existing paper, thesis, abstract, literature review, reviewer response or proposal. The purpose is to make the author's meaning clear in the register of the target document. Never promise to evade detection or bypass disclosure requirements.

## Read before editing

When polishing a manuscript, use the [principles](writing-principles.md), [cases](editing-examples.md) and [review guide](review.md) alongside this guide. Apply principles 1–4 and 18 to identify each claim, its limits and its evidence. Use 5–12 to understand the author's sequence without reorganizing it. For wording, use 13–17 and compare the **Revise** and **Keep** examples in the closest case. Keep a clear passage when the suggested edit solves no problem. If a guide is unavailable, identify the missing check.

1. Identify the document, audience, author instructions and intended venue. Use any supplied style requirements. When a specific current rule matters, check its authoritative source without sending confidential text. Without a venue or sample, follow consistent usage in the draft.
2. If the author supplied comparable work, note recurring choices in clause length, first person, transitions, placement of qualifications, terminology, spelling and notation. Match those choices when they serve the present text. Borrow no facts, citations or distinctive passages from the sample.
3. Map each paragraph to its purpose. For each substantive claim locate its estimate, comparator, population, time point, table, figure or reference as applicable. Mark which material is present, missing or inconsistent. In a rebuttal, distinguish the reviewer's words, the authors' answer and changes actually made. Preserve quoted reviewer text.
4. Audit first. For each issue identify the passage, the problem and the smallest useful change. In review-only mode return the findings and stop. In Polish, perform this check before revising and summarize only material changes afterward.

**Polish scope.** Keep all sections, headings, list items and paragraphs in their original order and preserve paragraph count. Keep the claims and their supporting evidence together. You may split or combine sentences within a paragraph when meaning, attribution and emphasis survive. If an edit requires adding a premise, changing an endpoint, moving a result across paragraphs or choosing a new interpretation, flag it for the author. Do not make that change silently.

## Sentence checks

- Replace generic openings, novelty claims and praise with the documented finding or problem. Remove empty emphasis, inflated descriptions, padding in lists and trailing clauses that imply unsupported significance. A specific technical term can be essential even if it often occurs in generic prose.
- Before cutting or replacing a transition, identify what it signals. Preserve a contrast, a reason, a consequence or a reversal of direction. In [case 2](editing-examples.md#2-explain-both-directions-of-a-relationship), “Conversely” marks the reverse relationship. “Also” signals addition. Omit the transition only if the wording itself makes the relationship equally clear.
- Treat “in recent years”, “it is worth noting”, “paves the way”, “novel”, “extensive” and “robust” as prompts to check what the phrase adds. Delete filler, keep documented distinctions and explain a comparison using its actual conditions. In a contribution list, identify the result behind each entry and keep required items intact.
- Let the subject and verb name the observed relationship. Replace vague agents such as “experts” only if the source identifies them. Avoid cycling synonyms for one measure. Use active or passive voice according to what deserves emphasis. Keep natural uses of “we”.
- Read long sentences for competing claims, buried subjects and shifting denominators. Split independent ideas when it helps. Keep each condition beside its result. Replace parenthetical em dashes in ordinary prose with commas, parentheses or separate sentences. Preserve technical punctuation, ranges, quoted text and mathematical minus signs.
- Check each verb against the design. Distinguish association, prediction, agreement, independent replication and causation. Keep warranted uncertainty and strong findings supported by the analysis. Reserve statistical significance for a supported comparison. A hedge cannot repair a claim with no evidence.
- Give the comparator, magnitude and uncertainty the author supplied. Use a reported range when it describes variation across settings and a reported summary when it describes the stated estimator. Preserve metric, direction, unit and baseline. Never invent a number, reanalyse data, select a new baseline or turn a range into an average.
- Retain every citation with its supported clause. Clarify how prior work relates to the finding when documented. A long citation list alone cannot establish consensus. Identify unsupported attribution or a missing source for the author when the output contract allows.
- Match the author's established register, including disciplinary terminology and spelling. Preserve accurate definitions, formulas, symbols, technical labels and meaningful repetition. Leave an effective sentence unchanged when the alternative is merely a stylistic preference.

## Preservation check

For manuscripts, apply [Review after revising](review.md#after-revising) and principle 18 to the changed passages in context. Compare verbs for timing, transitions for logic and sentence breaks for citation scope. If an edit alters the claim or leaves its support unclear, repair the wording or restore the original and flag any unresolved issue.

Compare source and revision paragraph by paragraph before delivery. Check every value, sign, range, unit, uncertainty interval, group assignment, formula, identifier, cross-reference, citation key and claim. Check negative results and words such as “only”, “among”, “may” and “after adjustment”. Keep the same figure or reference attached to the same statement. If a factual issue cannot be resolved within scope, retain the affected text, identify it and avoid certifying it.

For local UTF-8 text files with blank lines between paragraphs, the optional [checker](../scripts/check_polish.py) compares selected literals within each paragraph. Run it only when the files are available and reading them is authorized.

```sh
python3 scripts/check_polish.py original.txt revised.txt --protect "adjusted odds ratio"
```

Run from the skill directory. Repeat `--protect` for exact phrases, labels or formulas. The program lists affected paragraph numbers and categories without quoting the text. A change in literal order can trigger a warning even when the revision is correct. Inspect every difference. Formatted documents, equations outside common TeX delimiters, units, spelled-out numbers and semantic relationships require direct review. For pasted text, perform the same comparison directly without creating files.

## Deliver

Give the revised text and a short change report unless the author requests clean copy only. For each material change, name the affected passage, what improved and why. Identify unresolved evidence and any checks you could not perform. Confirm preservation only for what you compared. Never imply that checking a supplied citation marker verified the cited paper. Do not run an extra editing pass after approval.

## Examples

**Remove padding.** “It is worth noting that the median delay was 4 days (Table 2).” → “The median delay was 4 days (Table 2).” The estimate and attribution remain unchanged.

**Preserve qualification.** Keep “The estimate was imprecise and compatible with no difference.” Rewriting it as “The groups did not differ” would change the result.

**Flag an unsupported inference.** If the draft calls an unadjusted association a treatment effect, flag the unsupported causal claim. In a language-only edit, give a possible correction separately. Do not insert an invented adjustment or effect estimate.

**Match the response to the record.** When the authors have only proposed a sensitivity analysis, preserve “We plan to repeat the analysis.” An assertion that the work is complete requires an actual result.

[Editorial sources](../THIRD_PARTY_NOTICES.md)
