"""The local-model path of llm.py: JSON from prose, schema in the prompt, no JSON-schema option."""
from types import SimpleNamespace

import pytest

import llm


def reply(*blocks):
    return SimpleNamespace(content=list(blocks), stop_reason="end_turn",
                           usage=SimpleNamespace(input_tokens=1, output_tokens=1))


def block(kind, **fields):
    return SimpleNamespace(type=kind, **fields)


@pytest.fixture
def calls(monkeypatch):
    """Records what llm sends; no trace is written."""
    sent = []
    monkeypatch.setattr(llm.traces, "record", lambda *a, **k: None)

    def create(**kwargs):
        sent.append(kwargs)
        return sent_reply[0]

    monkeypatch.setattr(llm.client.messages, "create", create)
    sent_reply = [reply(block("text", text="{}"))]
    return SimpleNamespace(sent=sent, set_reply=lambda r: sent_reply.__setitem__(0, r))


def test_parse_json_takes_the_object_out_of_fences_and_prose():
    assert llm.parse_json('Sure:\n```json\n{"a": 1}\n```') == {"a": 1}


def test_parse_json_fails_loudly_without_an_object():
    with pytest.raises(ValueError):
        llm.parse_json("no object here")


def test_last_text_skips_a_thinking_block_at_the_end():
    response = reply(block("text", text="the answer"), block("thinking", thinking="..."))
    assert llm.last_text(response) == "the answer"


def test_local_schema_goes_into_the_prompt_not_the_format_option(calls, monkeypatch):
    monkeypatch.setattr(llm, "LOCAL", True)
    calls.set_reply(reply(block("text", text='{"intent": "other"}')))
    schema = {"type": "object", "properties": {"intent": {"type": "string"}}}

    assert llm.ask("hi", schema) == {"intent": "other"}
    sent = calls.sent[0]
    assert "format" not in sent["output_config"]
    assert '"intent"' in sent["messages"][0]["content"]


def test_claude_schema_still_uses_the_format_option(calls, monkeypatch):
    monkeypatch.setattr(llm, "LOCAL", False)
    calls.set_reply(reply(block("text", text='{"intent": "other"}')))
    schema = {"type": "object"}

    assert llm.ask("hi", schema) == {"intent": "other"}
    assert calls.sent[0]["output_config"]["format"] == {"type": "json_schema", "schema": schema}
    assert calls.sent[0]["messages"][0]["content"] == "hi"
