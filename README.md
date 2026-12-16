# Silent failure detector for AI conversations

**An independent proof of concept for Voker, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Voker. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Voker gives teams that ship AI assistants analytics on how their users' conversations actually go.

## The problem I think you face

Thumbs up and thumbs down are rare, so most failed conversations look fine in a dashboard. The real signals are in the text: the user corrects the assistant, asks the same thing again in different words, gets frustrated, asks for a human, or just leaves. A team that only counts explicit feedback thinks a topic is healthy when a third of its conversations are failing.

## What this proof of concept does

- Scans each conversation for corrections ('no, I meant'), rephrased repeats (word overlap with the previous user turn), frustration and requests for a human.
- Treats a conversation that ends after a correction or repeat, with no thanks, as abandoned.
- Combines the signals into a 0 to 1 failure score, with a closing thanks pulling the score down.
- Reports a silent failure rate per topic next to the thumbs-down rate, so teams see where the assistant actually struggles.

## How it works

```mermaid
flowchart TD
    L[Conversation logs] --> U[User turns]
    U --> C[Corrections: 'no, I meant', 'still not']
    U --> R[Rephrases: overlap with previous turn]
    U --> F[Frustration and human handoff requests]
    U --> T[Closing thanks]
    C --> A{Ends without resolution?}
    R --> A
    A --> S[Failure score 0 to 1]
    F --> S
    T --> S
    S --> D{Score over threshold?}
    D -->|yes| X[Silent failure]
    D -->|no| OK[Resolved]
    X --> P[Per-topic silent failure rate vs thumbs-down rate]
    OK --> P
```

## Architecture

```mermaid
flowchart LR
    APP[AI assistant] --> LOGS[(Conversation logs)]
    LOGS --> DET[detector.report]
    DET --> DASH[Topic dashboard]
    DET --> REV[Review queue of failed chats]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
c1 billing  score 0.00 resolved feedback=None  thanked
c2 billing  score 0.60 FAILED   feedback=None  corrections, rephrases, abandoned
c3 export   score 1.00 FAILED   feedback=None  corrections, frustration, abandoned, handoff
c4 export   score 0.00 resolved feedback=up  thanked
c5 export   score 0.42 FAILED   feedback=None  rephrases, abandoned
c6 billing  score 0.00 FAILED   feedback=down  

Per topic (what thumbs alone would tell you vs what actually happened):
  billing  3 convs  thumbs-down 33%  all failures found 67%
  export   3 convs  thumbs-down 0%  all failures found 67%
```

## What's in the repo

| File | What it does |
|---|---|
| `detector.py` | Signal extraction, scoring and per-topic report |
| `data/conversations.json` | Six mock conversations in two topics |
| `demo.py` | Scores each conversation and compares rates per topic |
| `tests/` | Tests for each signal and the report |

## What I inferred, and the limits

I inferred this from Voker's public description of conversation analytics for AI products. I don't know which signals you already track; regex and word overlap stand in for a classifier or embedding similarity, and the weights are hand-set for the demo.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
