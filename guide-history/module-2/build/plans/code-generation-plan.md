# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing `build_index.py` file to understand context
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get match objects with positions
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text slice positions: from match.end() to the start of next match (or end of text for last rule)
- [x] Extract and strip whitespace from each rule's text
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict with rule_id, title, text, full_content for each rule
- [x] Return the list of rule dicts
- [ ] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` to verify 12 rules extracted
- [ ] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v` to verify structure and boundaries

## Step 2: Implement search() in handbook_search.py
- [x] Read the existing `handbook_search.py` file to understand context
- [x] Call `embed_question(question)` to convert question to vector (let any exceptions propagate)
- [x] Call `open_collection()` to get ChromaDB collection (let FileNotFoundError propagate if index missing)
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from query response: ids[0], distances[0], metadatas[0] (Chroma returns nested lists)
- [x] Zip together ids, distances, and metadatas to build passages
- [x] For each passage, calculate score as `max(0, min(1, 1 - distance))` to clamp to [0, 1]
- [x] Extract rule_id, title, text, source from metadata dict
- [x] Build passage dict with rule_id, title, text, source, score
- [x] Sort passages by score descending (best first)
- [x] Return the sorted list of passage dicts
- [ ] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` to verify scoring
- [ ] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v` to verify format

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID patterns from the reply text
- [x] Build a set comprehension `{p["rule_id"] for p in passages}` for fast lookup
- [x] Filter found IDs: keep only those that exist in the passages set (case-sensitive)
- [x] Deduplicate while preserving order: iterate through found IDs, add to result list only if not already present
- [x] Return the filtered and deduplicated list of rule IDs
- [ ] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` to verify filtering

## Step 4: Run all module 2 tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass (live test skipped)
- [x] Check the summary line shows all passed

## Step 5: Build the handbook index
- [x] Run `uv run build_index.py` to generate the vector index
- [x] Verify output ends with "Rules indexed: 12"
- [x] Confirm `chroma_data/` directory is created with index files

## Step 6: Test integration with real questions
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify the response cites FIN-001
- [ ] Check that citations list only contains rules mentioned in the reply
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify FIN-099 does NOT appear in citations (it's fabricated)

## Step 7: Run code quality checks
- [ ] Run `uv run check.py`
- [ ] Verify every line shows PASS
- [ ] Fix any formatting, linting, or type issues if they appear

## Step 8: Final verification
- [ ] Review all three implemented functions for correctness
- [ ] Confirm no given files were modified (handler.py, helpers, locked tests)
- [ ] Verify success criteria are met
