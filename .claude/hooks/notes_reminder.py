#!/usr/bin/env python3
"""UserPromptSubmit hook: when the user talks about the notes or the family database, remind Claude how to read them.

Output goes to Claude as extra context (not shown as a user message). Silent for other prompts.
"""
import json
import re
import sys

REMINDER = (
    "The user is talking about notes (the family database table fgw_notes, or draft-mode notes on the Books pages). "
    "Read them from the table with Supabase execute_sql on project twvqvutrcobedvuhnzxq, not only from the device. "
    "Review every note against these categories, one line each: story, progression history (how the reader got to the page and what they had chosen), "
    "time (when it happened), hearts (the heart and stakes at that point), and any other comment. "
    "Book 4 notes have item ids like 4-1 and labels with 'Book 4'. Draft-mode notes have a star rating or 'No rating'. "
    "Before saying there is nothing new, check the table, and ask the reader to sign in on their device if the device may hold notes the table lacks. "
    "See research/lessons_opus.md, 'Reading the notes from the Books pages'."
)

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    prompt = str(data.get("prompt", ""))
    if not re.search(r"\b(notes?|database|fgw_notes|draft|comments?|feedback|supabase)\b", prompt, re.I):
        return 0
    out = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER}}
    print(json.dumps(out))
    return 0

if __name__ == "__main__":
    sys.exit(main())
