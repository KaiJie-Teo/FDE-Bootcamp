"""Ready before we start: the test orders, the parcel news, and small helpers that print each step."""
import csv
import json
import textwrap

ORDERS = json.load(open("data/orders.json"))
PARCELS = list(csv.DictReader(open("data/carrier.csv")))


def line(label, text):
    print(textwrap.fill(f"{label} {text}", 100, subsequent_indent="    "), flush=True)


def show(reply):
    """Print what came back: a request for one of our functions, or the answer."""
    for block in reply.content:
        if block.type == "tool_use":
            line("CLAUDE ASKS:", f"{block.name} {json.dumps(block.input)}")
        elif block.type == "text" and reply.stop_reason != "tool_use":
            line("CLAUDE ANSWERS:", block.text)


def tool(name, description, field):
    """One function, described for the model: its name, one sentence, and the value it needs."""
    schema = {"type": "object", "properties": {field: {"type": "string"}}, "required": [field]}
    return {"name": name, "description": description, "input_schema": schema}


def run_requests(reply, *functions):
    """Run every function the model asked for, print the result, and pack the results as the next messages."""
    results = []
    for block in reply.content:
        if block.type == "tool_use":
            function = {f.__name__: f for f in functions}[block.name]
            found = json.dumps(function(*block.input.values()))
            line("WE SEND:", found)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": found})
    return [{"role": "assistant", "content": reply.content}, {"role": "user", "content": results}]
