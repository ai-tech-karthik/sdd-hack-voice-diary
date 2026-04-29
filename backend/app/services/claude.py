import os
import json
import anthropic

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-6"


def synthesize_diary(transcript: list, user_name: str = "User") -> str:
    """Convert a session transcript into a first-person diary entry."""
    formatted = "\n".join(
        f"{msg.get('role', 'unknown').capitalize()}: {msg.get('message', '') or msg.get('content', '')}"
        for msg in transcript
        if isinstance(msg, dict)
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=(
            f"You are writing a thoughtful diary entry for {user_name}. Based on "
            "this conversation transcript, write a first-person diary entry that "
            "captures the day's reflections, feelings, and intentions. Plain prose, "
            "warm tone, 200-400 words."
        ),
        messages=[{"role": "user", "content": formatted}],
    )
    return response.content[0].text


def extract_persona(diary_text: str) -> dict:
    """Extract structured persona data from a diary entry. Retries up to 2 times on JSON parse failure."""
    system_prompt = (
        "Extract structured data from this diary entry. Return ONLY valid JSON, "
        "no explanation, no markdown. Schema:\n"
        "{\n"
        '  "people":        [{ "name": string, "is_new": bool, "relationship_label": string|null }],\n'
        '  "events":        [{ "label": string }],\n'
        '  "sentiments":    [{ "label": string, "score": -1|0|1 }],\n'
        '  "domain_scores": { "work": -1|0|1|null, "family": -1|0|1|null, "friends": -1|0|1|null },\n'
        '  "follow_up_items": [string]\n'
        "}\n"
        "Rules: only people mentioned by name; domain null if not mentioned; "
        "follow_up_items are unresolved items worth revisiting tomorrow; "
        "if uncertain about a score, use 0."
    )

    last_error = None
    for attempt in range(3):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": diary_text}],
        )
        raw = response.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            last_error = e
            continue

    raise ValueError(f"Failed to parse JSON after 3 attempts: {last_error}")


def generate_summary(period: str, sessions_data: dict) -> str:
    """Generate an encouraging summary for week or month."""
    domain_scores = sessions_data.get("domain_scores", {})

    def avg(scores):
        return sum(scores) / len(scores) if scores else None

    work_avg = avg(domain_scores.get("work", []))
    family_avg = avg(domain_scores.get("family", []))
    friends_avg = avg(domain_scores.get("friends", []))

    context_lines = [
        f"Sessions this period: {sessions_data.get('session_count', 0)}",
        f"People mentioned: {', '.join(sessions_data.get('people', []))}",
        "Domain scores:",
        f"  work:    {domain_scores.get('work', [])} → avg: {work_avg:.2f}" if work_avg is not None else "  work:    no data",
        f"  family:  {domain_scores.get('family', [])} → avg: {family_avg:.2f}" if family_avg is not None else "  family:  no data",
        f"  friends: {domain_scores.get('friends', [])} → avg: {friends_avg:.2f}" if friends_avg is not None else "  friends: no data",
        f"Notable events: {', '.join(sessions_data.get('events', []))}",
        f"Follow-ups resolved: {sessions_data.get('followups_resolved', 0)}",
    ]
    context_block = "\n".join(context_lines)

    # Gentle flag only if user explicitly requested summary (period param present)
    threshold_note = (
        "If a domain average is below -0.3 and the user has explicitly requested this "
        "summary, include one gentle observation — not a critique, just a noticing."
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=(
            "Based on this reflection data, write an encouraging 2-3 paragraph summary "
            "covering work, family, and friends. Highlight growth and meaningful moments. "
            + threshold_note
        ),
        messages=[{"role": "user", "content": context_block}],
    )
    return response.content[0].text
