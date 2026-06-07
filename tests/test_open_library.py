from shelfsense.open_library import (
    _candidate_from_search_doc,
    _candidate_from_work_payload,
    _description_from_payload,
)


def test_search_doc_candidate_parsing():
    candidate = _candidate_from_search_doc(
        {
            "key": "/works/OL20893680W",
            "title": "Piranesi",
            "author_name": ["Susanna Clarke"],
            "first_publish_year": 2020,
            "subject": ["Labyrinths", "Fiction"],
        }
    )

    assert candidate.title == "Piranesi"
    assert candidate.author == "Susanna Clarke"
    assert candidate.work_key == "/works/OL20893680W"
    assert candidate.subjects == ["Labyrinths", "Fiction"]


def test_work_payload_description_parsing():
    candidate = _candidate_from_work_payload(
        {
            "title": "Example Work",
            "description": {"value": "A useful description."},
            "subjects": ["Memory"],
            "first_publish_date": "May 2020",
        },
        "/works/OL1W",
    )

    assert candidate.description == "A useful description."
    assert candidate.first_publish_year == 2020
    assert candidate.source_url == "https://openlibrary.org/works/OL1W"


def test_description_accepts_string_or_mapping():
    assert _description_from_payload("Plain text") == "Plain text"
    assert _description_from_payload({"value": "Mapped text"}) == "Mapped text"
    assert _description_from_payload(None) == ""
