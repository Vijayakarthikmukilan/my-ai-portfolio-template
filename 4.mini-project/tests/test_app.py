import json
import sys
import types

# Lightweight import stubs keep unit tests runnable before requirements are installed.
streamlit_stub = types.ModuleType("streamlit")
streamlit_stub.secrets = {}
sys.modules.setdefault("streamlit", streamlit_stub)

dotenv_stub = types.ModuleType("dotenv")
dotenv_stub.load_dotenv = lambda: None
sys.modules.setdefault("dotenv", dotenv_stub)

groq_stub = types.ModuleType("groq")
groq_stub.Groq = type("Groq", (), {})
groq_stub.APIConnectionError = type("APIConnectionError", (Exception,), {})
groq_stub.APITimeoutError = type("APITimeoutError", (Exception,), {})
sys.modules.setdefault("groq", groq_stub)

import pandas as pd
import pytest

import Headline_Categorizer as hc
from Headline_Categorizer import (
    REQUIRED_COLUMNS, CATEGORIES, _extract_json,
    validate_and_clean_dataframe, create_daily_brief, _groq_json,
    categorize_headlines
)

def sample_df():
    return pd.DataFrame([
        {"headline_id":"A1","published_at":"2026-12-14T09:00:00+05:30","source":"Sample",
         "headline":"Council approves revised budget","snippet":"The council published its budget."},
        {"headline_id":"A2","published_at":"2026-12-14T09:10:00+05:30","source":"Sample",
         "headline":"Team names squad for tournament","snippet":"The team announced its squad."},
    ])

def test_valid_csv_schema_and_rows():
    result = validate_and_clean_dataframe(sample_df())
    assert len(result) == 2
    assert list(result.columns) == REQUIRED_COLUMNS

def test_empty_dataframe_rejected():
    with pytest.raises(ValueError, match="empty"):
        validate_and_clean_dataframe(pd.DataFrame(columns=REQUIRED_COLUMNS))

def test_missing_columns_rejected():
    with pytest.raises(ValueError, match="missing required"):
        validate_and_clean_dataframe(pd.DataFrame({"headline":["A"]}))

def test_duplicate_headlines_removed():
    frame = sample_df()
    frame.loc[1, "headline"] = frame.loc[0, "headline"]
    result = validate_and_clean_dataframe(frame)
    assert len(result) == 1

def test_blank_headline_rows_removed():
    frame = sample_df()
    frame.loc[0, "headline"] = " "
    result = validate_and_clean_dataframe(frame)
    assert len(result) == 1

def test_json_parser_plain_json():
    assert _extract_json('{"items": []}') == {"items": []}

def test_json_parser_markdown_fence():
    assert _extract_json('```json\n{"items": []}\n```') == {"items": []}

def test_groq_json_uses_configured_model():
    captured = {}
    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            class Msg: content = '{"ok": true}'
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()
    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    assert _groq_json(FakeClient(), "test-model", "test prompt") == {"ok": True}
    assert captured["model"] == "test-model"

def test_groq_json_uses_strict_schema_for_gpt_oss():
    captured = {}
    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            class Msg: content = '{"items": []}'
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()
    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    schema = {"type": "object", "properties": {"items": {"type": "array"}}}
    _groq_json(
        FakeClient(),
        "openai/gpt-oss-20b",
        "Return JSON.",
        response_schema=schema,
    )
    assert captured["response_format"]["type"] == "json_schema"
    assert captured["response_format"]["json_schema"]["strict"] is True
    assert captured["max_completion_tokens"] == 2048
    assert captured["reasoning_effort"] == "low"

def test_groq_json_retries_failed_json_validation():
    calls = []

    class ValidationError(Exception):
        status_code = 400

    class FakeCompletions:
        def create(self, **kwargs):
            calls.append(kwargs["max_completion_tokens"])
            if len(calls) == 1:
                raise ValidationError("json_validate_failed")
            class Msg: content = '{"ok": true}'
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()
    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    assert _groq_json(FakeClient(), "test-model", "Return JSON.") == {"ok": True}
    assert calls == [2048, 4096]

def test_groq_json_retries_rate_limit(monkeypatch):
    calls = {"count": 0}
    sleeps = []

    class RateLimitError(Exception):
        status_code = 429

    class FakeCompletions:
        def create(self, **kwargs):
            calls["count"] += 1
            if calls["count"] == 1:
                raise RateLimitError("rate_limit_exceeded")
            class Msg: content = '{"ok": true}'
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()

    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    monkeypatch.setattr(hc.time, "sleep", sleeps.append)
    assert _groq_json(FakeClient(), "test-model", "test prompt") == {"ok": True}
    assert calls["count"] == 2
    assert sleeps == [1.0]

def test_groq_json_honors_rate_limit_wait_message(monkeypatch):
    calls = {"count": 0}
    sleeps = []

    class RateLimitError(Exception):
        status_code = 429

    class FakeCompletions:
        def create(self, **kwargs):
            calls["count"] += 1
            if calls["count"] == 1:
                raise RateLimitError("Please try again in 5.5275s")
            class Msg: content = '{"ok": true}'
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()

    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    monkeypatch.setattr(hc.time, "sleep", sleeps.append)
    assert _groq_json(FakeClient(), "test-model", "test prompt") == {"ok": True}
    assert calls["count"] == 2
    assert sleeps == [5.5275]

def test_categorize_headlines_uses_15_item_batches(monkeypatch):
    frame = pd.DataFrame([
        {"headline_id": f"A{index}", "published_at": "2026-12-14",
         "source": "Sample", "headline": f"Headline {index}", "snippet": "Sample snippet"}
        for index in range(16)
    ])
    captured = {"batch_sizes": [], "progress": []}

    class FakeCompletions:
        def create(self, **kwargs):
            user_prompt = kwargs["messages"][1]["content"]
            import re
            rows = json.loads(re.search(r"INPUT_ROWS:\n(.+)$", user_prompt, re.S).group(1))
            captured["batch_sizes"].append(len(rows))
            items = [
                {"headline_id": row["headline_id"], "category": "Other",
                 "is_clickbait": False, "clickbait_reason": ""}
                for row in rows
            ]
            class Msg: content = json.dumps({"items": items})
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()

    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    result = categorize_headlines(
        frame,
        FakeClient(),
        progress_callback=lambda completed, total: captured["progress"].append((completed, total)),
    )
    assert len(result) == 16
    assert captured["batch_sizes"] == [15, 1]
    assert captured["progress"] == [(1, 2), (2, 2)]

def test_run_analysis_falls_back_when_model_is_unavailable(monkeypatch):
    models_tried = []

    class FakeGroq:
        def __init__(self, **kwargs):
            pass

    class ModelNotFoundError(Exception):
        status_code = 404

    def fake_categorize(data, client, model, progress_callback=None):
        models_tried.append(model)
        if model == hc.DEFAULT_MODEL:
            raise ModelNotFoundError("model_not_found")
        return data

    monkeypatch.setattr(hc, "Groq", FakeGroq)
    monkeypatch.setattr(hc, "categorize_headlines", fake_categorize)
    monkeypatch.setattr(hc, "create_daily_brief", lambda data, client, model: [])

    categorized, brief = hc.run_analysis(sample_df(), "test-key")

    assert categorized.equals(sample_df())
    assert brief == []
    assert models_tried == [hc.DEFAULT_MODEL, hc.MODEL_FALLBACKS[0]]

def test_categorize_headlines_retries_only_missing_ids(monkeypatch):
    frame = sample_df()
    request_ids = []

    class FakeCompletions:
        def create(self, **kwargs):
            user_prompt = kwargs["messages"][1]["content"]
            rows = json.loads(user_prompt.split("INPUT_ROWS:\n", 1)[1])
            request_ids.append([row["headline_id"] for row in rows])
            if len(request_ids) == 1:
                returned_rows = rows[:1]
            else:
                returned_rows = rows
            items = [
                {"headline_id": row["headline_id"], "category": "Business",
                 "is_clickbait": False, "clickbait_reason": ""}
                for row in returned_rows
            ]
            class Msg: content = json.dumps({"items": items})
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()

    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    monkeypatch.setattr(hc.time, "sleep", lambda _: None)
    result = categorize_headlines(frame, FakeClient(), batch_size=2)
    assert request_ids == [["A1", "A2"], ["A2"]]
    assert result["category"].tolist() == ["Business", "Business"]
    assert result["needs_review"].tolist() == [False, False]

def test_categorize_headlines_flags_items_omitted_after_retries(monkeypatch):
    frame = sample_df()

    class FakeCompletions:
        def create(self, **kwargs):
            user_prompt = kwargs["messages"][1]["content"]
            rows = json.loads(user_prompt.split("INPUT_ROWS:\n", 1)[1])
            items = [
                {"headline_id": row["headline_id"], "category": "Sports",
                 "is_clickbait": False, "clickbait_reason": ""}
                for row in rows if row["headline_id"] == "A1"
            ]
            class Msg: content = json.dumps({"items": items})
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()

    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create

    monkeypatch.setattr(hc.time, "sleep", lambda _: None)
    result = categorize_headlines(frame, FakeClient(), batch_size=2)
    missing = result.set_index("headline_id").loc["A2"]
    assert missing["category"] == "Other"
    assert bool(missing["needs_review"])
    assert "review manually" in missing["review_note"]

def test_brief_validates_unknown_ids():
    class FakeCompletions:
        def create(self, **kwargs):
            class Msg: content = json.dumps({"sentences":[{"text":"A fact.","headline_ids":["UNKNOWN"]}]})
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()
    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create
    with pytest.raises(ValueError, match="not in the uploaded CSV"):
        create_daily_brief(sample_df(), FakeClient())

def test_brief_enforces_200_word_limit():
    words = " ".join(["word"] * 201)
    class FakeCompletions:
        def create(self, **kwargs):
            class Msg: content = json.dumps({"sentences":[{"text":words,"headline_ids":["A1"]}]})
            class Choice: message = Msg()
            class Response: choices = [Choice()]
            return Response()
    class FakeClient:
        class chat:
            class completions:
                create = FakeCompletions().create
    result = create_daily_brief(sample_df(), FakeClient())
    assert result == []

def test_all_categories_defined():
    assert CATEGORIES == ["Politics","Business","Tech","Sports","Science","Entertainment","Other"]

def test_dataset_minimum_rows_and_columns():
    data = pd.read_csv("data/headlines.csv")
    assert len(data) >= 120
    assert list(data.columns) == REQUIRED_COLUMNS
