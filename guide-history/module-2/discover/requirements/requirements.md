# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions by searching the company handbook instead of relying on Gemini's training data. The desk must cite only rules that actually exist in the handbook, never made-up rule IDs, so the Finance team can verify every answer against the source.

## Functional Requirements

### FR1: Parse handbook into searchable passages
**What:** Split the Finance handbook into individual rule passages, one per rule.
**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find rule headings (e.g., "### **FIN-001 Meals**"). Each rule's text extends from the end of its heading to the start of the next heading or end of document, with leading/trailing whitespace trimmed.
**Output:** A list of dicts, each with `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the rule's content), and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"` for embedding).
**Test:** Split the saved handbook and verify exactly 12 rules are extracted. Spot-check that FIN-001 (Meals) contains "2,500" and doesn't include text from FIN-003.

### FR2: Search by semantic similarity
**What:** Find the handbook passages most relevant to a user's question using vector embeddings.
**How:** The `search()` function embeds the question using `embed_question()` (Gemini's RETRIEVAL_QUERY task type), queries the ChromaDB collection using `open_collection()`, and returns the TOP_K (5) closest passages. Each passage includes its metadata plus a similarity score. If the index is missing, `open_collection()` raises a FileNotFoundError with the message "The handbook index is missing. Please run: uv run build_index.py", and `search()` lets this error propagate without catching it.
**Score calculation:** `score = max(0, min(1, 1 - distance))` where distance is the cosine distance ChromaDB returns. Clamping ensures the score stays in [0, 1].
**Output:** A list of passage dicts sorted by score (best first), each with `rule_id`, `title`, `text`, `source`, and `score`.
**Test:** With a fake embedder pointing at FIN-003, verify FIN-003 comes first with score > 0.99. Verify all scores are in [0, 1] and sorted descending.

### FR3: Filter citations to real rule IDs
**What:** Extract rule IDs the AI mentions in its reply, keeping only those the search actually found.
**How:** The `found_rule_ids()` function scans the reply text for rule IDs matching `\b[A-Z]+-\d{3}\b` (e.g., FIN-001), checks each against the passages' rule_id fields (case-sensitive), and returns only the matches. Duplicate mentions are deduplicated, preserving the order of first occurrence.
**Output:** A list of rule IDs (strings) in the order the reply first mentions them.
**Guardrail enforcement:** If Gemini invents a rule ID like FIN-099 that wasn't in the search results, it's excluded from the returned list, so the desk never shows it as a citation.
**Test:** Given passages with FIN-001 and FIN-003, and a reply mentioning "FIN-099 and FIN-001", verify only ["FIN-001"] is returned.

## Guardrails

**G1: No fabricated citations**
The desk must never show a made-up rule ID (like FIN-099) as a source. `found_rule_ids()` acts as a filter: only rule IDs that appear in both the reply AND the search results are returned. This is enforced in plain Python without AI calls, so it cannot be bypassed by prompt manipulation.

**G2: Preserve rule boundaries**
Each rule's text must be isolated: `split_into_rules()` stops at the next heading, so FIN-001's text never includes FIN-003's content. This ensures citations are precise and verifiable.

**G3: Score integrity**
Search scores represent true semantic similarity. Scores are clamped to [0, 1] to handle rare edge cases where ChromaDB might return unusual distance values. The best match (highest score) always comes first.

**G4: Clear error for missing index**
If the handbook index hasn't been built, `search()` lets the FileNotFoundError from `open_collection()` propagate unchanged. The error message tells users exactly what to do: "The handbook index is missing. Please run: uv run build_index.py". The search function doesn't hide this error by catching it or returning empty results.

## Testing Strategy

**Unit tests (tests/test_module2.py, locked):**
- Handbook splitting: 12 rules extracted, each with correct structure, text boundaries preserved
- Search with fake embedder: closest passage comes first, scores in [0, 1] and sorted
- Citation filtering: made-up rule IDs excluded, order preserved, deduplication works

**Integration tests (success criteria):**
- Build the index: `uv run build_index.py` reports "Rules indexed: 12"
- Real question: `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- Fabricated rule: `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation

**Code quality:**
- `uv run check.py` passes (linting, type checking, formatting)
