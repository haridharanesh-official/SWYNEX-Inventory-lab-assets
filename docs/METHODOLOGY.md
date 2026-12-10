# Methodology

1. Review the task brief, learning guide and submission checklist. Inspect the practice CSV, dictionary and validation template before implementation.
2. Read the practice CSV as bytes and compute SHA-256. Decode the same bytes for CSV parsing, validate the six fields and reject invalid records before writing results.
3. Group by asset, tally severity and decisions, collect services and event types, and preserve the source event IDs. Reconcile the register with the full input in automated tests.
4. Read the input again and compare its SHA-256. Store the initial bytes as the working copy and write the register, summary, and integrity evidence. Each artifact is replaced individually from a temporary file in the same directory.
5. Run the automated suite and all three CLI validation cases. Reopen the generated CSV and JSON, verify against the expected counts, and check the working copy and source hashes. Hash the four accepted artifacts and compare after each rejected run.
6. Fill the supplied template's rows from the observed CLI exits and diagnostics. Preserve the source template and save the full transcript for review.

Input validation precedes writing the durable working copy. The workflow diagram shows the working snapshot first because parsing uses the exact bytes captured for that copy.
