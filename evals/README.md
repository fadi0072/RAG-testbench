# Evaluation set

`golden.jsonl`: one line per question, written against `data/demo/`:

```json
{"question": "Wie viele Urlaubstage habe ich?", "expected_document": "Urlaubsrichtlinie.pdf", "expected_fact": "30"}
```

Measured per config version: retrieval hit rate (expected document in `sources`), answer contains the fact, "I don't know" rate for out-of-scope questions, and latency. This is the baseline the Testing Tool builds on.
