# Writeup

A few honest notes up front: this is what I produced inside a limited time box, no AI was used, exception handling is essentially absent, and the design is deliberately the simplest thing that could work for 7 known snippets rather than a general-purpose extractor.

## Approach

I split `snippets.txt` into per-message chunks by detecting the `=== snippet_N ===` headers, then for each chunk ran two regexes — one for the year, one for the value — followed by a small per-company "converter" callable that handles unit conversion or arithmetic (e.g. kilotons → tons, EU decimal commas, percentage-based deltas). The mapping from company → `(year_pattern, value_pattern, converter)` lives in a single `IDENTIFIERS` dict, so adding a new report shape is one entry plus, if needed, one short function.

I considered going broader — generic numeric+unit NER, or an LLM with a structured-output schema — but for 7 snippets a hand-tuned table felt honest and easy to audit.

## Assumptions

- Each snippet's first line contains a header that lets me match it to one of the known company schemas. If the header text changes between years, the identifier check breaks silently.
- Each company reports in a stable format. Real reports drift year over year, which would invalidate most of these regexes.
- "Annual emissions" means whatever the snippet itself emphasises — for snippet_6 I followed the explicit note that points to Scope 1 only.
- For snippet_5, the relevant figure is the **derived** 2024 number (8,000 t reduced by 15%), not the raw 2023 baseline.

## Edge cases

- **snippet_2** has no emissions data → empty array.
- **snippet_4** uses European number formatting (`1.234,56`); handled in the converter.
- **snippet_5** states a 2024 reduction relative to a 2023 baseline; I compute the 2024 value from the percentage. The 2023 datapoint (8,000 t) is currently dropped — arguably it should also be returned as a second array entry.
- **snippet_6** lists Scope 1/2/3 plus a total; the snippet itself disambiguates ("Annual emissions refers to Scope 1 only"), so I extract 2,000.
- **snippet_7** is a markdown table with three years. I currently emit only the latest column (15,900 / 2024); a more complete answer would emit all three rows by parsing the header.

## Scaling

For 100k documents this approach falls over fast. Hand-written regexes per emitter don't scale, and the chunking assumes a uniform header format. A more realistic pipeline would be: (1) classify the document type (or detect "no emissions data"), (2) route to a templated extractor for known formats, (3) fall back to an LLM with a `pydantic` schema and regex-based validators as guardrails. Patterns would be compiled once at module load, files streamed instead of `readlines()`-ed, and work parallelised across processes.

## Time spent


Roughly 140~ minutes (becaused I liked the task and wanted to create a Rust solution as well.). With another hour I would: emit all years for snippet_7, return both datapoints for snippet_5, replace the line-index chunker with a single `re.split`, add proper logging instead of `print`, and write a handful of unit tests against the seven snippets so future regex tweaks can't silently regress.
