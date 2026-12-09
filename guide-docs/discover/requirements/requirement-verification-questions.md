# Requirements Verification Questions - Module 2

## Question 1: Handling malformed handbook content
If the handbook has content between rules (after one rule's text but before the next heading), where should it go?

**Options:**
- A. Append it to the previous rule's text
- B. Skip it entirely (not in any rule)
- C. This won't happen (the handbook format guarantees no gaps)
- D. Other (please describe)

**Recommended:** A - Append it to the previous rule's text
**Reasoning:** A rule's text should run "to the start of the next heading", which means everything between headings belongs to the current rule.

[Answer]: A

---

## Question 2: Score clamping for negative distances
Chroma can return negative distances in rare cases. Should the score be clamped?

**Options:**
- A. Clamp to [0, 1]: max(0, min(1, 1 - distance))
- B. Fail with an error if distance is negative or > 1
- C. Trust that cosine distance is always in [0, 1]
- D. Other (please describe)

**Recommended:** A - Clamp to [0, 1]
**Reasoning:** The module says "kept between 0 and 1", which implies clamping for safety.

[Answer]: A

---

## Question 3: Rule ID matching strictness
Should `found_rule_ids()` match rule IDs case-sensitively?

**Options:**
- A. Case-sensitive only (FIN-001 matches, fin-001 doesn't)
- B. Case-insensitive (FIN-001, fin-001, Fin-001 all match)
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommended:** A - Case-sensitive only
**Reasoning:** The RULE_ID pattern uses `[A-Z]+-\d{3}`, and all handbook rules use uppercase. Gemini will likely cite them correctly.

[Answer]: A

---

## Question 4: Duplicate rule IDs in reply
If the reply mentions FIN-001 multiple times, should `found_rule_ids()` return it once or multiple times?

**Options:**
- A. Once (deduplicate, preserving first occurrence order)
- B. Multiple times (every mention)
- C. Once per unique position in the passages list
- D. Other (please describe)

**Recommended:** A - Once (deduplicate)
**Reasoning:** The docstring says "in the order the reply first names them", which implies deduplication.

[Answer]: A

---

## Question 5: Empty or whitespace-only rule text
If a rule heading is followed immediately by another heading (no text between them), what should happen?

**Options:**
- A. Include the rule with empty string as text
- B. Skip that rule entirely (don't include it)
- C. This won't happen (every rule has content)
- D. Other (please describe)

**Recommended:** A - Include the rule with empty string as text
**Reasoning:** The function should be robust and include all rules found by the pattern, even if unusual.

[Answer]: A

---

## Question 6: Order of passages in search results
Should passages be sorted strictly by score (highest first)?

**Options:**
- A. Yes, sorted by score descending (best first)
- B. Keep Chroma's natural order (which is by score anyway)
- C. Sort by rule_id alphabetically for consistency
- D. Other (please describe)

**Recommended:** A - Yes, sorted by score descending
**Reasoning:** The docstring says "best first", and tests verify this ordering.

[Answer]: A

---

## Assumptions

1. **Handbook format is stable:** The saved handbook in `handbook/finance-policy.md` represents the expected format after `clean_markdown()` is applied.

2. **Exactly 12 rules:** The saved handbook contains exactly 12 rules matching the `RULE_ID_PATTERN`.

3. **ChromaDB query returns distances:** The `collection.query()` method returns distances in its result structure that we convert to scores.

4. **No partial rule IDs:** A reference like "FIN-01" (missing digit) or "FIN-001-2" (extra part) should not match rule FIN-001.

5. **TOP_K limit:** The search returns at most TOP_K (5) passages, even if the collection has more.

6. **Gemini's citations are in natural language:** The reply is prose that may mention rule IDs anywhere in sentences, not structured output.
