"""
Wise Diary — Seed Data Script
Populates 5 realistic sessions for demo screenshots.

To run:
    docker-compose exec backend python seed_data.py

Or locally (with DATABASE_URL set):
    python seed_data.py
"""

import uuid
import json
import hashlib
import os
import sys
from datetime import datetime, timedelta

# Add the backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load .env if present
from dotenv import load_dotenv
load_dotenv()

# ── Configure these before running ──────────────────────────────────────────
USER_NAME = "Karthik"
AGENT_NAME = "Aria"
KNOWN_PEOPLE = {
    "Priya":   "wife",
    "Ravi":    "colleague",
    "Arun":    "friend",
    "Maya":    "daughter",
}
NUM_SESSIONS = 5
# ─────────────────────────────────────────────────────────────────────────────

from app.database import engine, Base, SessionLocal
from app.models import (
    UserProfile, Session, DiaryEntry, Entity, Person,
    SessionEntity, DomainScore, Summary
)

Base.metadata.create_all(bind=engine)


SESSIONS_DATA = [
    {
        "days_ago": 5,
        "transcript": [
            {"role": "assistant", "message": "Hey Karthik, how was your day?"},
            {"role": "user", "message": "It was pretty good actually. Had a big sprint planning meeting that went really well. The team seems energized."},
            {"role": "assistant", "message": "That sounds positive! What went well in the sprint planning?"},
            {"role": "user", "message": "We finally got alignment on the roadmap priorities. Ravi pushed back on some scope but we worked it out."},
            {"role": "assistant", "message": "Good that you resolved it. How are you feeling overall?"},
            {"role": "user", "message": "Tired but satisfied. Priya made dinner and we had a nice evening together. Maya was excited about her school project."},
            {"role": "assistant", "message": "That's a lovely way to end the day. What are you planning for tomorrow?"},
            {"role": "user", "message": "Early standup, then I want to get the architecture doc drafted before lunch."},
        ],
        "diary": """Today felt like one of those rare days where things actually clicked into place. The sprint planning meeting that I had been dreading turned out to be surprisingly productive — we finally achieved alignment on the roadmap priorities that have been causing friction for weeks. Ravi raised some fair concerns about scope creep, and while it required some back-and-forth, we landed somewhere everyone could commit to.

There's a certain tiredness that comes from a full day of collaborative problem-solving, but it's the good kind — the kind that comes with satisfaction rather than frustration. Coming home to Priya's cooking was exactly what I needed. We had a quiet evening together, and Maya was buzzing with excitement about her school project, which was infectious.

Tomorrow I'm planning to get the architecture document drafted in the morning before things get busy again. I feel clear-headed about what needs to happen.""",
        "people": [
            {"name": "Priya", "relationship": "wife"},
            {"name": "Ravi", "relationship": "colleague"},
            {"name": "Maya", "relationship": "daughter"},
        ],
        "events": ["Sprint planning meeting", "Architecture doc"],
        "sentiments": [{"label": "satisfied", "score": 1}],
        "domain_scores": {"work": 1, "family": 1, "friends": 0},
        "follow_ups": ["Architecture doc before lunch"],
    },
    {
        "days_ago": 4,
        "transcript": [
            {"role": "assistant", "message": "Yesterday you mentioned the architecture doc before lunch — how did that go?"},
            {"role": "user", "message": "Got it done! Took till 2pm but it's out for review. Ravi gave some good feedback already."},
            {"role": "assistant", "message": "Nice progress. How was the rest of the day?"},
            {"role": "user", "message": "Lunch with Arun — hadn't seen him in a while. Caught up on life. He's going through a rough patch at work."},
            {"role": "assistant", "message": "How did that feel?"},
            {"role": "user", "message": "A bit heavy honestly. I want to help but I don't know what to say. Made me appreciate my own situation more."},
            {"role": "assistant", "message": "That makes sense. What are you feeling right now?"},
            {"role": "user", "message": "Grateful I think. And a little guilty for being so busy lately."},
        ],
        "diary": """The architecture document is finally out for review — it took until 2pm rather than the morning I had planned, but it's done. Ravi already sent some thoughtful feedback, which tells me he actually read it carefully rather than just skimming.

The highlight of the day was lunch with Arun. It had been too long. Somewhere in catching up on each other's lives, I realized he's going through a difficult stretch at work — the kind of uncertainty that's hard to sit with. I found myself listening more than talking, not entirely sure what the right words were. There's something uncomfortable about watching a friend struggle and not having a clear way to help.

It left me feeling grateful for my own circumstances, but also a little guilty about how caught up in my own momentum I get. I want to be more intentional about checking in with the people I care about.""",
        "people": [
            {"name": "Arun", "relationship": "friend"},
            {"name": "Ravi", "relationship": "colleague"},
        ],
        "events": ["Architecture doc review", "Lunch with Arun"],
        "sentiments": [{"label": "grateful", "score": 1}, {"label": "guilty", "score": -1}],
        "domain_scores": {"work": 1, "family": 0, "friends": 0},
        "follow_ups": ["Check in with Arun next week"],
    },
    {
        "days_ago": 3,
        "transcript": [
            {"role": "assistant", "message": "Hey Karthik, how was your day?"},
            {"role": "user", "message": "Honestly pretty draining. Two back-to-back client calls that ran long, and then a production issue in the afternoon."},
            {"role": "assistant", "message": "That sounds tough. How did you handle the production issue?"},
            {"role": "user", "message": "We got it resolved in about 90 minutes. Ravi was solid — kept calm and focused. But it ate into the evening."},
            {"role": "assistant", "message": "How are things at home tonight?"},
            {"role": "user", "message": "Priya was understanding but I could tell she was disappointed we couldn't do our evening walk. I promised we'd do it tomorrow."},
            {"role": "assistant", "message": "What do you want to capture about today?"},
            {"role": "user", "message": "That even hard days have something in them. Ravi was great today. And I remembered why I like what I do — the problem-solving part."},
        ],
        "diary": """Today was genuinely hard. Back-to-back client calls that stretched well past their scheduled slots, and then a production incident that dropped into the afternoon like a stone. By the time we had it resolved — about 90 minutes of focused troubleshooting — the day had a different shape than I intended.

Ravi was excellent through all of it. The kind of calm, methodical presence that makes stressful situations manageable. I made a mental note to tell him that properly.

The evening was a casualty. Priya and I had planned our walk, which has become a small ritual we both look forward to, and I had to cancel. She was gracious about it, but I could see the disappointment. I promised tomorrow.

What I want to hold from today: even in the hard days, there are things worth noting. I remembered why I actually enjoy this work — the problem-solving, the pulling-together-under-pressure part. That hasn't gotten old.""",
        "people": [
            {"name": "Priya", "relationship": "wife"},
            {"name": "Ravi", "relationship": "colleague"},
        ],
        "events": ["Production incident", "Client calls"],
        "sentiments": [{"label": "drained", "score": -1}],
        "domain_scores": {"work": 0, "family": -1, "friends": 0},
        "follow_ups": ["Evening walk with Priya tomorrow", "Tell Ravi he did great"],
    },
    {
        "days_ago": 2,
        "transcript": [
            {"role": "assistant", "message": "Yesterday you mentioned the evening walk with Priya — did you manage it?"},
            {"role": "user", "message": "Yes! We did it. Forty minutes around the neighborhood. Really needed that."},
            {"role": "assistant", "message": "That's great. How was the rest of the day?"},
            {"role": "user", "message": "Work was lighter. Had some focused deep work time in the morning — rare and precious. Maya had a presentation at school."},
            {"role": "assistant", "message": "How did Maya's presentation go?"},
            {"role": "user", "message": "She crushed it apparently. Her teacher sent a note home. Priya was glowing."},
            {"role": "assistant", "message": "What a nice day. How are you feeling?"},
            {"role": "user", "message": "Genuinely happy. Like the rhythm is back. I also told Ravi he did great during the incident — he seemed really touched."},
        ],
        "diary": """Today was the kind of day that reminds me what the good rhythm feels like. The morning gave me something rare and precious: two uninterrupted hours of deep work. No meetings, no Slack interruptions, just thinking and building. I had forgotten how much I miss that mode.

Maya had her school presentation today, and by all accounts she was brilliant. Her teacher sent home a note — Priya read it to me and I could see how proud she was. These moments have a way of centering everything else.

The evening walk with Priya happened — forty minutes through the neighborhood, talking about nothing and everything. This is the thing I want to protect.

I also remembered to tell Ravi he was exceptional during yesterday's incident. He seemed genuinely touched, which made me realize I should say things like that more often and not just think them.""",
        "people": [
            {"name": "Priya", "relationship": "wife"},
            {"name": "Maya", "relationship": "daughter"},
            {"name": "Ravi", "relationship": "colleague"},
        ],
        "events": ["Maya's school presentation", "Evening walk"],
        "sentiments": [{"label": "happy", "score": 1}],
        "domain_scores": {"work": 1, "family": 1, "friends": 1},
        "follow_ups": ["Protect morning deep work blocks"],
    },
    {
        "days_ago": 1,
        "transcript": [
            {"role": "assistant", "message": "Hey Karthik, how was your day?"},
            {"role": "user", "message": "Busy end of week. Lots of wrapping up. But I felt in control of it, which is good."},
            {"role": "assistant", "message": "What went well?"},
            {"role": "user", "message": "Closed out three open items from the sprint. Architecture doc got approved with minor revisions."},
            {"role": "assistant", "message": "Nice. How's your headspace going into the weekend?"},
            {"role": "user", "message": "Good. We're taking Maya to the park tomorrow. Arun might join us. Simple plan, no agenda."},
            {"role": "assistant", "message": "That sounds like exactly what weekends are for. Anything on your mind?"},
            {"role": "user", "message": "Just feeling like the week ended better than it started. Grateful for that."},
        ],
        "diary": """End of week. The kind of Friday where you close the laptop and actually feel like things are in a reasonable state.

Three open items from the sprint closed out. The architecture document got approved — there were some minor revisions requested, but nothing that changed the direction. The week that started with a production incident ended with a document getting approved. I'll take that arc.

The weekend plan is deliberately simple: take Maya to the park tomorrow morning. Arun might come along, which would be good — I want to check in on how he's doing. No agenda, no optimized schedule. Just time.

I notice I've been saying "grateful" a lot this week. I think that's accurate. The rhythm isn't always there, but when it is, it's worth naming.""",
        "people": [
            {"name": "Maya", "relationship": "daughter"},
            {"name": "Arun", "relationship": "friend"},
        ],
        "events": ["Sprint closure", "Architecture doc approved", "Weekend park plan"],
        "sentiments": [{"label": "grateful", "score": 1}, {"label": "content", "score": 1}],
        "domain_scores": {"work": 1, "family": 1, "friends": 1},
        "follow_ups": ["Check in on Arun at the park"],
    },
]


def clear_existing_data(db):
    """Clear all existing data — script is idempotent."""
    db.query(Summary).delete()
    db.query(DomainScore).delete()
    db.query(SessionEntity).delete()
    db.query(Person).delete()
    db.query(DiaryEntry).delete()
    db.query(Entity).delete()
    db.query(Session).delete()
    db.query(UserProfile).delete()
    db.commit()
    print("Cleared existing data.")


def seed(db):
    # Create user profile
    profile = UserProfile(
        id=1,
        name=USER_NAME,
        agent_name=AGENT_NAME,
        conversation_duration_min=15,
        prayer_duration_min=5,
    )
    db.add(profile)
    db.commit()

    entity_cache: dict[str, Entity] = {}
    person_cache: dict[str, Person] = {}

    def get_or_create_entity(label: str, etype: str) -> Entity:
        key = f"{etype}:{label}"
        if key in entity_cache:
            return entity_cache[key]
        entity = Entity(id=str(uuid.uuid4()), type=etype, label=label)
        db.add(entity)
        db.flush()
        entity_cache[key] = entity
        return entity

    now = datetime.utcnow()

    for i, sd in enumerate(SESSIONS_DATA):
        session_time = now - timedelta(days=sd["days_ago"], hours=21, minutes=30)

        session = Session(
            id=str(uuid.uuid4()),
            started_at=session_time,
            ended_at=session_time + timedelta(minutes=18),
            status="complete",
            transcript=json.dumps(sd["transcript"]),
            diary_synthesis_status="complete",
            extraction_status="complete",
            next_session_notification=sd.get("follow_ups", [""])[0] if sd.get("follow_ups") else None,
        )
        db.add(session)
        db.flush()

        # Diary entry
        db.add(DiaryEntry(
            id=str(uuid.uuid4()),
            session_id=session.id,
            content=sd["diary"],
            is_fallback=False,
            created_at=session.ended_at,
        ))

        # People
        for person_data in sd["people"]:
            name = person_data["name"]
            rel = person_data["relationship"]
            entity = get_or_create_entity(name, "person")

            if name not in person_cache:
                person_rec = Person(
                    id=str(uuid.uuid4()),
                    entity_id=entity.id,
                    relationship_label=rel,
                )
                db.add(person_rec)
                db.flush()
                person_cache[name] = person_rec

            existing = db.query(SessionEntity).filter(
                SessionEntity.session_id == session.id,
                SessionEntity.entity_id == entity.id,
            ).first()
            if not existing:
                db.add(SessionEntity(session_id=session.id, entity_id=entity.id, sentiment_score=0))

        # Events
        for event_label in sd["events"]:
            entity = get_or_create_entity(event_label, "event")
            existing = db.query(SessionEntity).filter(
                SessionEntity.session_id == session.id,
                SessionEntity.entity_id == entity.id,
            ).first()
            if not existing:
                db.add(SessionEntity(session_id=session.id, entity_id=entity.id))

        # Sentiments
        for sentiment_data in sd["sentiments"]:
            label = sentiment_data["label"]
            score = sentiment_data["score"]
            entity = get_or_create_entity(label, "sentiment")
            existing = db.query(SessionEntity).filter(
                SessionEntity.session_id == session.id,
                SessionEntity.entity_id == entity.id,
            ).first()
            if not existing:
                db.add(SessionEntity(session_id=session.id, entity_id=entity.id, sentiment_score=score))

        # Domain scores
        for domain, score in sd["domain_scores"].items():
            if score is not None:
                entity = get_or_create_entity(domain, "domain")
                existing = db.query(SessionEntity).filter(
                    SessionEntity.session_id == session.id,
                    SessionEntity.entity_id == entity.id,
                ).first()
                if not existing:
                    db.add(SessionEntity(
                        session_id=session.id,
                        entity_id=entity.id,
                        domain=domain,
                        sentiment_score=score,
                    ))
                db.add(DomainScore(session_id=session.id, domain=domain, score=score))

        db.commit()
        print(f"  Session {i+1}/{NUM_SESSIONS} seeded: {session_time.strftime('%Y-%m-%d')}")

    # Generate summaries
    _seed_summaries(db, now)
    print("Seed complete.")


def _seed_summaries(db, now):
    week_content = """Over the past week, Karthik moved through a range of experiences with genuine presence and care. On the work front, there was real momentum — a sprint planning session that finally achieved alignment, an architecture document completed and approved, and a production incident handled with composure and teamwork. The week showed what's possible when focus and collaboration come together.

In family life, the small rituals proved themselves again. An evening walk with Priya, Maya's school presentation earning praise from her teacher, a simple weekend park plan — these weren't grand gestures, but they were the connective tissue of a good week. The quality of attention Karthik brought to these moments is something to build on.

One thread worth holding: the intention to stay present for Arun, who is navigating a difficult patch at work. That impulse toward checking in on friends is worth following. The week ended on a note of quiet gratitude — a sign of perspective that speaks for itself."""

    month_content = """This month's reflections show a person who is learning to notice what matters and act on it, even in the middle of a full and demanding life. The themes that recur across sessions — deep work, family rituals, checking in on friends, saying appreciative things out loud — tell a story of someone actively shaping their days rather than just getting through them.

At work, the capacity to navigate both the creative work (architecture, planning) and the reactive work (incidents, client calls) without losing the thread is a genuine strength. The moments where Karthik named what was hard — the production incident, the draining day — while also finding what was worth appreciating, reflect a mature relationship with difficulty.

Family has been a consistent source of grounding this month. The evening walks, Maya's milestones, the simple presence of home — these show up as anchors rather than afterthoughts. Friends, particularly Arun, are on the radar even when life is busy, which is something worth continuing to nurture."""

    for period, content, days in [("week", week_content, 7), ("month", month_content, 30)]:
        cutoff = now - timedelta(days=days)
        db.add(Summary(
            period_type=period,
            period_start=cutoff,
            period_end=now,
            content=content,
        ))
    db.commit()
    print("  Summaries seeded.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        clear_existing_data(db)
        print(f"Seeding {NUM_SESSIONS} sessions for {USER_NAME}...")
        seed(db)
    finally:
        db.close()
