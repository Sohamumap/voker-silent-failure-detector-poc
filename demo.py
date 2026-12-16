import json
from detector import report
rows, topics = report(json.load(open("data/conversations.json")))
for r in rows:
    s = r["signals"]
    flags = [k for k in ("corrections", "rephrases", "frustration") if s[k]] + [k for k in ("abandoned", "handoff", "thanked") if s[k]]
    print(f"{r['id']} {r['topic']:8} score {r['score']:.2f} {'FAILED  ' if r['failed'] else 'resolved'} feedback={r['feedback']}  {', '.join(flags)}")
print("\nPer topic (what thumbs alone would tell you vs what actually happened):")
for t, v in topics.items():
    print(f"  {t:8} {v['conversations']} convs  thumbs-down {v['thumbs_down_rate']:.0%}  all failures found {v['silent_fail_rate']:.0%}")
