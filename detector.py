"""Silent failure detector for AI assistant conversations.

Most failed conversations never get a thumbs-down. Users rephrase the same question,
correct the assistant ("no, I meant..."), repeat themselves, or simply leave. This module
scans conversation logs for those signals, scores each conversation, and reports a real
resolution rate per topic instead of relying on explicit feedback."""
import re

CORRECTION = re.compile(r"\b(no,|not what i|i meant|that's wrong|that is wrong|wrong answer|you misunderstood|try again|still not)\b", re.I)
FRUSTRATION = re.compile(r"(\?\?+|!!+|\bugh\b|\bseriously\b|\buseless\b|talk to (a )?human|real person|agent please)", re.I)
THANKS = re.compile(r"\b(thanks|thank you|perfect|that worked|got it|great)\b", re.I)


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - {"the", "a", "i", "to", "my", "is", "how", "do", "can", "you", "it", "me"}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def signals(conv):
    users = [t["text"] for t in conv["turns"] if t["role"] == "user"]
    s = {"corrections": 0, "rephrases": 0, "frustration": 0, "thanked": False, "abandoned": False, "handoff": False}
    for i, u in enumerate(users):
        if CORRECTION.search(u):
            s["corrections"] += 1
        if FRUSTRATION.search(u):
            s["frustration"] += 1
        if re.search(r"human|real person|agent please", u, re.I):
            s["handoff"] = True
        if i and jaccard(tokens(u), tokens(users[i - 1])) >= 0.5:
            s["rephrases"] += 1
    s["thanked"] = bool(users and THANKS.search(users[-1]))
    last = conv["turns"][-1]
    s["abandoned"] = last["role"] == "assistant" and last.get("asks_question", False) is False and not s["thanked"] and len(users) > 1 and (s["corrections"] or s["rephrases"])
    return s


def score(s):
    """0 = clearly resolved, 1 = clearly failed."""
    x = 0.35 * min(s["corrections"], 2) / 2 + 0.25 * min(s["rephrases"], 2) / 2 + 0.2 * min(s["frustration"], 1)
    x += 0.3 if s["abandoned"] else 0
    x += 0.4 if s["handoff"] else 0
    x -= 0.4 if s["thanked"] else 0
    return max(0.0, min(1.0, x))


def report(convs, threshold=0.4):
    by_topic = {}
    rows = []
    for c in convs:
        s = signals(c)
        f = score(s)
        failed = f >= threshold or c.get("feedback") == "down"
        rows.append({"id": c["id"], "topic": c["topic"], "score": round(f, 2), "failed": failed, "signals": s, "feedback": c.get("feedback")})
        t = by_topic.setdefault(c["topic"], [0, 0, 0])
        t[0] += 1
        t[1] += failed
        t[2] += c.get("feedback") == "down"
    return rows, {k: {"conversations": n, "silent_fail_rate": f / n, "thumbs_down_rate": d / n} for k, (n, f, d) in by_topic.items()}
