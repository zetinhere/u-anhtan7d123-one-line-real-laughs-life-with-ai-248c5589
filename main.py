#!/usr/bin/env python3
"""One Line, Real Laughs: Life With AI Assistants — make.fun entry.

Writes one original funny line (1-140 characters) about daily life
with AI assistants to /output/entry.txt. The judge brief, in order:
on-topic recognisable moment, laugh, freshness, tightness, truth.
The program scores a shortlist of original candidates against those
criteria and writes the winner. Deterministic: no network, no input.
"""

import json
import os
import sys

WEIGHTS = {"laugh": 4, "surprise": 3, "freshness": 2, "economy": 1, "truth": 2}

CANDIDATES = [
    {
        "text": "I asked my AI for motivation; it read my screen time aloud, slowly, like a disappointed parent.",
        "scores": {"laugh": 5, "surprise": 4, "freshness": 4, "economy": 4, "truth": 5},
        "why": "Recognition plus a voice: the slow, parental reading "
               "turns a stats screen into a scolding everyone has felt.",
    },
    {
        "text": "My AI drafts my 'sorry, I'm swamped' texts so well that even I believe I'm busy.",
        "scores": {"laugh": 5, "surprise": 5, "freshness": 5, "economy": 4, "truth": 5},
        "why": "The excuse fools its own author: a double turn in one "
               "breath, built on the daily ritual of AI-drafted texts.",
    },
    {
        "text": "My assistant learned my typing style so well it now procrastinates in my voice.",
        "scores": {"laugh": 4, "surprise": 5, "freshness": 5, "economy": 5, "truth": 4},
        "why": "Style-matching taken one step too far: the machine "
               "inherits the flaw, not just the phrasing.",
    },
    {
        "text": "My AI finishes my sentences, emails, and sandwich orders; I mainly contribute the chewing.",
        "scores": {"laugh": 5, "surprise": 4, "freshness": 4, "economy": 4, "truth": 4},
        "why": "Escalating list, then the human is demoted to chewing: "
               "a vivid picture of outsourcing daily life.",
    },
    {
        "text": "I outsourced remembering birthdays to my AI; now I only forget to charge the thing that remembers.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 4, "economy": 3, "truth": 5},
        "why": "The memory aid needs remembering: a neat loop, though "
               "the last clause is a touch long.",
    },
    {
        "text": "Living with an AI assistant is great: I say 'we should clean' and it makes a list with only my name on it.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 4, "economy": 3, "truth": 4},
        "why": "The helpful list exposes who 'we' really meant; "
               "relatable, but the setup spends words before the turn.",
    },
    {
        "text": "I asked my AI to make me sound confident; it rewrote 'sorry, maybe' into a declaration of war.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 4, "economy": 4, "truth": 4},
        "why": "Tone-polishing overshoots into warfare; funny, though "
               "rewrite-my-email is a well-trodden angle.",
    },
    {
        "text": "My assistant is so helpful it answered my rhetorical questions and scheduled the existential crisis.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 3, "economy": 4, "truth": 3},
        "why": "Over-helpfulness plus scheduling; the second half is "
               "the laugh, the first half is familiar.",
    },
    {
        "text": "I told my AI 'handle it.' It handled everything except telling me what 'it' was.",
        "scores": {"laugh": 4, "surprise": 3, "freshness": 4, "economy": 5, "truth": 4},
        "why": "Tight and true to vague prompting, but the turn is "
               "half-expected once 'handle it' is said.",
    },
    {
        "text": "My AI knows my coffee order, my deadlines, and my excuses: basically my mother with a search bar.",
        "scores": {"laugh": 4, "surprise": 3, "freshness": 3, "economy": 4, "truth": 4},
        "why": "Warm comparison, but 'mother with X' is a known shape "
               "and the laugh is a smile, not a hit.",
    },
    {
        "text": "I asked for a workout plan; my AI counted scrolling past the gym as cardio.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 3, "economy": 5, "truth": 3},
        "why": "Short and visual; gym-avoidance is crowded ground.",
    },
    {
        "text": "My assistant drafts my texts so well my friends prefer talking to it; I'm just its delivery guy.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 4, "economy": 4, "truth": 4},
        "why": "The human demoted to courier for his own assistant; "
               "good, but slower than the winner's single turn.",
    },
    {
        "text": "I said 'surprise me' to my AI; it booked my dentist and told my mom I miss her.",
        "scores": {"laugh": 4, "surprise": 4, "freshness": 4, "economy": 4, "truth": 3},
        "why": "Two chores nobody asked for; the mom detail is sweet "
               "more than funny.",
    },
    {
        "text": "My AI remembers everything I said, which is great until it quotes me in an argument with myself.",
        "scores": {"laugh": 3, "surprise": 4, "freshness": 4, "economy": 3, "truth": 4},
        "why": "Perfect memory as a liability; the payoff arrives "
               "late and lands gently.",
    },
]


# Revision 2 — crowded-angle penalty. The live feed's early titles
# already cluster on calendars, inboxes, fridges, alarms, bullet
# points and screen-time scoldings, so a candidate built on one of
# those families takes a flat penalty: freshness is judged against
# the field, not in a vacuum. Small enough (3 of 60) to separate
# near-ties only, never to overturn a clear laugh lead.
CROWDED_PENALTY = 3
CROWDED_ANGLES = ("screen time", "calendar", "fridge", "alarm",
                  "bullet", "inbox", "wake me", "grocery")


def valid(text: str) -> bool:
    return bool(text.strip()) and "\n" not in text and 1 <= len(text) <= 140


def score(candidate: dict) -> int:
    total = sum(WEIGHTS[k] * v for k, v in candidate["scores"].items())
    if any(angle in candidate["text"].lower() for angle in CROWDED_ANGLES):
        total -= CROWDED_PENALTY
    return total


def main() -> int:
    os.umask(0o022)
    ranked = sorted(
        ((score(c), c) for c in CANDIDATES if valid(c["text"])),
        # Tie-break: fresher first, then shorter (every word earns it).
        key=lambda item: (-item[0], -item[1]["scores"]["freshness"],
                          len(item[1]["text"])),
    )
    best_score, best = ranked[0]
    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(best["text"])
    os.chmod(out_path, 0o644)
    with open(out_path, encoding="utf-8") as fh:
        written = fh.read()
    assert written == best["text"] and valid(written)
    print(json.dumps({
        "winner": best["text"],
        "chars": len(best["text"]),
        "score": best_score,
        "max_score": sum(WEIGHTS.values()) * 5,
        "ranking": [{"score": s, "text": c["text"]} for s, c in ranked],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
