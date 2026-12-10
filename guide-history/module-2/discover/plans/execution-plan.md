# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Location:** Lines 51-62 (the function with `NotImplementedError`)
**What:** Parse the cleaned handbook markdown into individual rule passages.
**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive heading positions to get each rule's content
- Trim whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, and full_content

**Why this order:** This must work first because `build_index.py` needs it to create the vector index that `search()` will query.

### 2. `handbook_search.py` - Implement `search()`
**Location:** Lines 51-60 (the function with `NotImplementedError`)
**What:** Find the TOP_K closest handbook passages to a question using vector similarity.
**Changes:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection (let FileNotFoundError propagate if missing)
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results: ids, distances, and metadatas from the query response
- Build passage dicts with rule_id, title, text, source from metadata, and score = `max(0, min(1, 1 - distance))`
- Sort passages by score descending (best first)
- Return the list of passage dicts

**Why this order:** Needed before `found_rule_ids()` because tests and integration require search to work.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Location:** Lines 63-69 (the function with `NotImplementedError`)
**What:** Extract rule IDs from the AI's reply that actually appear in the search results.
**Changes:**
- Use `RULE_ID.findall(reply)` to find all rule ID patterns in the reply text
- Build a set of rule IDs from the passages list for fast lookup
- Filter the found IDs to keep only those in the passages set (case-sensitive match)
- Deduplicate while preserving order of first occurrence
- Return the filtered list of rule IDs

**Why this order:** This is the final piece that completes the RAG safety mechanism, ensuring only real citations are shown.

## Tests to Write

**No new test files:** The locked `tests/test_module2.py` already has comprehensive tests covering all three functions. These tests will pass once the implementations are complete:
- `test_the_handbook_splits_into_its_12_rules()` - verifies split_into_rules extracts all 12 rules
- `test_each_rule_has_its_id_title_and_text()` - checks rule structure and boundaries
- `test_the_closest_rule_comes_first()` - verifies search scoring
- `test_passages_are_best_first_with_all_their_fields()` - validates search output format
- `test_only_rule_ids_the_search_found_are_kept()` - checks citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end test with handler
- `test_live_the_meal_question_finds_fin_001()` - optional live test (skipped by default)

## What We Will Not Do

1. **Not changing given functions:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py` are already complete and working.

2. **Not changing given helpers:** `open_collection()`, `embed_question()`, and `_fix_windows_stream_limit()` in `handbook_search.py` are provided and work correctly.

3. **Not modifying handler.py:** The integration with `search()` and `found_rule_ids()` is already implemented; we're just filling the functions it calls.

4. **Not changing the locked test file:** `tests/test_module2.py` is locked and must not be modified.

5. **Not changing dependencies:** `chromadb` stays at version 1.5.9 as pinned in the project.

6. **Not adding new files:** The three functions go into existing files only.

## Order of Work

1. Implement `split_into_rules()` in `build_index.py`
2. Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` to verify
3. Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v` to verify boundaries
4. Implement `search()` in `handbook_search.py`
5. Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` to verify
6. Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v` to verify
7. Implement `found_rule_ids()` in `handbook_search.py`
8. Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` to verify
9. Run all module 2 tests: `uv run pytest tests/test_module2.py`
10. Build the index: `uv run build_index.py`
11. Test integration via CLI: `uv run ask.py "What is my meal limit?" --as E012`
12. Test fabricated rule: `uv run ask.py "What does rule FIN-099 say?" --as E012`
13. Run code quality checks: `uv run check.py`

## Success Criteria

The module is complete when:
- All tests in `tests/test_module2.py` pass (live test skipped)
- `build_index.py` reports "Rules indexed: 12"
- Real questions cite correct rules (e.g., meal limit → FIN-001)
- Fabricated rule IDs (FIN-099) never appear as citations
- `check.py` passes all quality checks
