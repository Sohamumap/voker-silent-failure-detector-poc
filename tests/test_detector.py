from detector import signals, score, report

def conv(*texts, topic="t", fb=None):
    turns = []
    for i, t in enumerate(texts):
        turns.append({"role": "user" if i % 2 == 0 else "assistant", "text": t})
    return {"id": "x", "topic": topic, "feedback": fb, "turns": turns}

def test_thanks_is_resolved():
    assert score(signals(conv("how do I reset password", "click reset", "thanks!"))) == 0

def test_rephrase_and_abandon_fails():
    s = signals(conv("schedule weekly export email", "download it", "schedule weekly export to email", "download it"))
    assert s["rephrases"] == 1 and s["abandoned"] and score(s) >= 0.4

def test_handoff_request_fails():
    assert score(signals(conv("help", "sure", "let me talk to a human"))) >= 0.4

def test_report_rates():
    rows, topics = report([conv("a b c", "x", "thanks"), conv("no, I meant the other one please", "x", "no, I meant the other one please", "x")])
    assert topics["t"]["silent_fail_rate"] == 0.5 and topics["t"]["thumbs_down_rate"] == 0
