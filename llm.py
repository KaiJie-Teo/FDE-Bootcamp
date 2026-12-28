"""Talk to Claude, or to a local model through Ollama: one function for every call."""
import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

import traces

load_dotenv()
client = Anthropic()  # ANTHROPIC_BASE_URL points it at a local Ollama server when set
# The one place the model name lives. LLM_MODEL overrides it, e.g. gemma4:12b for a local run.
MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")
# A local server (Ollama) does not take the JSON-schema option, so the schema goes into the prompt.
LOCAL = "anthropic.com" not in str(client.base_url)
# US dollars per million tokens (input, output), per model, from Anthropic's pricing page.
# A model missing here is stored with no cost, never with a guessed one.
PRICES = {"claude-sonnet-5-5": (2.0, 10.0)}


def cost(model, usage):
    """The cost of one call from its tokens, or None for a model with no price."""
    if model not in PRICES:
        return None
    price_in, price_out = PRICES[model]
    return (usage.input_tokens * price_in + usage.output_tokens * price_out) / 1_000_000


def parse_json(text):
    """The JSON object in a model's reply, even when it is wrapped in code fences or prose."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError(f"no JSON object in reply: {text[:200]!r}")
    return json.loads(text[start:end + 1])


def last_text(response):
    """The text of the last text block: a local model may put a thinking block first or last."""
    return next(block.text for block in reversed(response.content) if block.type == "text")


def ask(prompt, schema=None, model=MODEL, usage=None):
    """Send one prompt. Return the text, or a dict that fits the schema."""
    config = {"effort": "low"}
    if schema and not LOCAL:
        config["format"] = {"type": "json_schema", "schema": schema}
    if schema and LOCAL:
        prompt = (f"{prompt}\n\nReply with only one JSON object that matches this JSON schema, "
                  f"and nothing else:\n{json.dumps(schema)}")
    response = client.messages.create(
        model=model,
        max_tokens=1000,
        output_config=config,
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        traces.record("ask", model, prompt, f"refusal: {response.stop_details.category}",
                      response.usage, cost(model, response.usage))
        raise ValueError(response.stop_details.category)
    if usage is not None:
        usage.append(response.usage)
    text = last_text(response)
    traces.record("ask", model, prompt, text, response.usage, cost(model, response.usage))
    if schema:
        return parse_json(text) if LOCAL else json.loads(text)
    return text


def chat(system, tools, messages, usage=None):
    """One turn of the tool-using conversation. Return the response."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        output_config={"effort": "low"},
        system=system,
        tools=tools,
        messages=messages,
    )
    if usage is not None:
        usage.append(response.usage)
    traces.record("chat", MODEL, {"system": system, "messages": messages}, response.content,
                  response.usage, cost(MODEL, response.usage))
    return response
