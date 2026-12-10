"""Guards the POST /v1/query response shape the Testing Tool depends on.
The example is copied from the design document."""

from app.schemas.query import QueryResponse

DESIGN_EXAMPLE = {
    "answer": "Sie haben 30 Urlaubstage pro Jahr [1].",
    "sources": [
        {
            "id": "chk_812",
            "document": "Urlaubsrichtlinie.pdf",
            "page": 3,
            "text": "Jeder Mitarbeiter hat Anspruch auf 30 Urlaubstage...",
            "score": 0.82,
        }
    ],
    "config_version": 4,
    "latency_ms": 1840,
}


def test_design_example_parses_and_roundtrips():
    assert QueryResponse.model_validate(DESIGN_EXAMPLE).model_dump() == DESIGN_EXAMPLE


def test_contract_fields_are_frozen():
    schema = QueryResponse.model_json_schema()
    assert set(schema["required"]) == {"answer", "sources", "config_version", "latency_ms"}
    source = schema["$defs"]["Source"]
    assert set(source["properties"]) == {"id", "document", "page", "text", "score"}
