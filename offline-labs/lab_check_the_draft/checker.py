"""The checks of this lab. Plain Python, no AI and no key. Don't read on before you have tried: the answers are here."""
import json, os

def _open(name):                          # Udemy's workspace puts all files into one folder
    return open(os.path.join("data", name) if os.path.exists(os.path.join("data", name)) else name, encoding="utf-8")

NOTES = _open("discovery-notes.md").read().rstrip("\n").split("\n")
DRAFT = json.load(_open("draft.json"))
VERDICTS = ["ok", "wrong line", "only an estimate", "invented", "wrong person"]
_RIGHT = {1: "ok", 2: "wrong line", 3: "wrong line", 4: "only an estimate", 5: "ok", 6: "wrong person", 7: "invented", 8: "ok"}
_WHY = {
    1: "Line 21 says exactly this. It is still his word, so the document should say who said it.",
    2: "The claim is right, but line 8 is our question. The answer is one line lower.",
    3: "The claim is right, but line 10 is about other stores. The refund rule is one line lower.",
    4: "Line 22 says \"about\" and has a question mark: nobody has counted.",
    5: "Line 58 says it.",
    6: "Line 23 is the wish of the Head of Customer Support. A customer does not care how busy the agents are.",
    7: "Line 49 says that nobody knows the amount. The draft filled the gap with a number.",
    8: "Line 30 says it.",
}

def _say(ok, text):
    print(("[PASS] " if ok else "[FAIL] ") + text)
    return ok

def check_lines(found):
    """Task 1: every claim stands next to its own line of the notes."""
    if not isinstance(found, dict) or len(found) != len(DRAFT):
        return _say(False, "found should hold one line for each claim. Run the cell again from its first row.")
    for c in DRAFT:
        if found.get(c["number"]) != NOTES[c["line"] - 1]:
            return _say(False, f"Claim {c['number']}: that is not line {c['line']} of the notes. Hint: a Python list starts at 0, the notes start at line 1.")
    return _say(True, "Every claim stands next to its line. Now a person has to read them.")

def check_verdicts(verdicts):
    """Task 2: what is wrong with each claim. Says which claims to read again, not the answer."""
    odd = [n for n in _RIGHT if verdicts.get(n) not in VERDICTS]
    if odd:
        return _say(False, f"No verdict yet for claim {', '.join(map(str, odd))}. Use one of: {', '.join(VERDICTS)}.")
    wrong = [n for n in _RIGHT if verdicts[n] != _RIGHT[n]]
    if wrong:
        return _say(False, f"{len(_RIGHT) - len(wrong)} of {len(_RIGHT)} are right. Read again: claim {', '.join(map(str, wrong))}.")
    _say(True, "All eight. Five claims must change before the sponsor reads this:")
    for n, why in _WHY.items():
        if _RIGHT[n] != "ok":
            print(f"   {n}. {_RIGHT[n]}: {why}")
    return True

def check_fix(right_lines, story):
    """Task 3: the two right line numbers, and the customer's own reason."""
    for n in (2, 3):
        if right_lines.get(n) != {2: 9, 3: 11}[n]:
            return _say(False, f"Claim {n}: open the notes and look at the lines around line {DRAFT[n - 1]['line']}.")
    s = story.lower() if isinstance(story, str) else ""
    if "so that" not in s or "..." in s:
        return _say(False, "Finish the story: so that ... what does the customer get?")
    end = s.split("so that", 1)[1]
    if "stop answering" in end or "agents stop" in end or len(end.split()) < 3:
        return _say(False, "This is still the wish of the support team. What does the customer get?")
    _say(True, "Right lines, and your story has a reason of its own. Read it once more: would a customer say it?")
    print("   Ours: so that I do not have to wait for an agent.")
    return True
