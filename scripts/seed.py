"""Seed curated content into the database.

Usage (from the project root):
    .venv/bin/python -m scripts.seed

Idempotent: existing rows (matched by name/title) are skipped, so it is safe
to run repeatedly. Helplines and support centers join in Phase 9.
"""

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.core import security
from app.models.challenge import DailyChallenge
from app.models.exercise import BreathingExercise
from app.models.resource import Resource
from app.models.support import Helpline, SupportCenter
from app.models.user import User
from app.repositories import user_repository

EXERCISES: list[dict] = [
    {
        "name": "Box Breathing",
        "description": "Steady four-count breathing used to calm focus under pressure.",
        "icon": "box",
        "pattern": [
            {"phase": "inhale", "seconds": 4},
            {"phase": "hold", "seconds": 4},
            {"phase": "exhale", "seconds": 4},
            {"phase": "hold_empty", "seconds": 4},
        ],
    },
    {
        "name": "4-7-8 Relaxing Breath",
        "description": "A longer exhale that helps you fall asleep faster.",
        "icon": "moon",
        "pattern": [
            {"phase": "inhale", "seconds": 4},
            {"phase": "hold", "seconds": 7},
            {"phase": "exhale", "seconds": 8},
        ],
    },
    {
        "name": "Deep Calm Breathing",
        "description": "Slow, deep breaths — this exercise can help reduce stress and anxiety.",
        "icon": "lotus",
        "pattern": [
            {"phase": "inhale", "seconds": 4},
            {"phase": "hold", "seconds": 2},
            {"phase": "exhale", "seconds": 6},
        ],
    },
    {
        "name": "Energizing Breath",
        "description": "A quick pattern to wake up your mind before studying or working.",
        "icon": "sun",
        "pattern": [
            {"phase": "inhale", "seconds": 6},
            {"phase": "exhale", "seconds": 2},
        ],
    },
]

RESOURCES: list[dict] = [
    {
        "title": "Managing Anxiety",
        "category": "anxiety",
        "summary": "Simple tips to feel calmer.",
        "icon": "sprout",
        "read_minutes": 4,
        "content": (
            "Anxiety is your body's alarm system working overtime. It is uncomfortable, "
            "but it is not dangerous — and there are practical ways to turn the volume down.\n\n"
            "1. Name it to tame it. Saying 'I am feeling anxious right now' moves activity "
            "from the emotional part of your brain to the thinking part, and the feeling "
            "usually softens.\n\n"
            "2. Slow your exhale. Breathing out longer than you breathe in (like the "
            "4-7-8 pattern in Breathing Exercises) signals your nervous system that you "
            "are safe.\n\n"
            "3. Ground yourself with 5-4-3-2-1: notice 5 things you can see, 4 you can "
            "touch, 3 you can hear, 2 you can smell, 1 you can taste.\n\n"
            "4. Take the smallest next step. Anxiety grows when everything feels urgent. "
            "Pick one tiny action — a glass of water, a two-minute tidy — and let that be enough.\n\n"
            "Remember: feeling anxious some days is normal. It becomes a reason to seek "
            "support when it stops you living your life for weeks at a time."
        ),
    },
    {
        "title": "Better Sleep",
        "category": "sleep",
        "summary": "Tips for restful nights.",
        "icon": "moon",
        "read_minutes": 3,
        "content": (
            "Sleep is your mind's nightly maintenance. When it slips, mood, focus and "
            "stress tolerance slip with it.\n\n"
            "1. Keep a regular rhythm — go to bed and wake up at similar times, even on "
            "weekends. Your body clock loves predictability.\n\n"
            "2. Give yourself a wind-down. Dim the lights and put screens away 30-60 "
            "minutes before bed. Try the 4-7-8 breathing exercise instead of scrolling.\n\n"
            "3. Keep your bed for sleep. If your mind is racing, get up, sit somewhere "
            "dim, and do something boring until you feel sleepy again.\n\n"
            "4. Watch the late caffeine — coffee, tea, and energy drinks after 2pm can "
            "still be whispering to your brain at midnight.\n\n"
            "One rough night is normal. A month of them is worth talking to someone about."
        ),
    },
    {
        "title": "Self-Care Tips",
        "category": "self-care",
        "summary": "Small habits, big impact.",
        "icon": "heart",
        "read_minutes": 3,
        "content": (
            "Self-care is not bubble baths and expensive treats. It is the small, "
            "repeatable habits that keep your tank from running empty.\n\n"
            "1. Move a little every day. A ten-minute walk changes your brain chemistry "
            "more than any motivational quote.\n\n"
            "2. Eat like someone you are taking care of. Regular meals, some water, "
            "the occasional vegetable.\n\n"
            "3. Keep one tiny promise to yourself daily — make your bed, stretch for "
            "two minutes, message a friend. Trust in yourself is built one kept promise at a time.\n\n"
            "4. Schedule joy like it matters, because it does. Put something you actually "
            "enjoy on the calendar before the busy stuff eats the whole week.\n\n"
            "Start with one tip. Small habits beat big plans."
        ),
    },
    {
        "title": "When to Seek Help",
        "category": "help",
        "summary": "Know the signs.",
        "icon": "people",
        "read_minutes": 4,
        "content": (
            "Self-help tools are powerful, and they have limits. Reaching out for "
            "professional support is a sign of self-awareness, not weakness — it is "
            "what a strong person does when a load is too heavy to carry alone.\n\n"
            "Consider seeking support if, for more than two weeks, you notice:\n\n"
            "- Feeling down, hopeless, or numb most of the day\n"
            "- Losing interest in things you used to enjoy\n"
            "- Big changes in sleep, appetite, or energy\n"
            "- Struggling to keep up with school, work, or relationships\n"
            "- Using alcohol or other substances to cope\n"
            "- Thoughts of harming yourself or that life is not worth living\n\n"
            "If you are in immediate danger, call 112 right now. For free mental health "
            "support you can also reach Befrienders Kenya on 1199 — you deserve to be heard.\n\n"
            "Talking to a counselor, doctor, or trusted adult early makes problems "
            "smaller, not bigger. You do not have to wait for a crisis to ask for help."
        ),
    },
]


def seed_exercises(db: Session) -> int:
    """Insert missing breathing exercises. Returns how many were added."""
    added = 0
    for data in EXERCISES:
        exists = (
            db.query(BreathingExercise).filter(BreathingExercise.name == data["name"]).first()
        )
        if exists:
            continue
        db.add(BreathingExercise(**data))
        added += 1
    if added:
        db.commit()
    return added


HELPLINES: list[dict] = [
    {
        "name": "Emergency - 112",
        "phone": "112",
        "description": "Free mental health support and all emergencies.",
        "hours": "24/7",
    },
    {
        "name": "Befrienders Kenya",
        "phone": "1199",
        "description": "Confidential emotional support for anyone feeling distressed.",
        "hours": "24/7",
    },
    {
        "name": "Childline Kenya",
        "phone": "116",
        "description": "Free helpline for children and young people in need.",
        "hours": "24/7",
    },
]

SUPPORT_CENTERS: list[dict] = [
    {
        "name": "Mathari National Teaching & Referral Hospital",
        "address": "P.O. Box 30344, Nairobi",
        "phone": "+254 20 888 888",
        "city": "Nairobi",
        "lat": -1.2601,
        "lng": 36.8419,
        "services": "Psychiatric care, counseling, outpatient clinics",
    },
    {
        "name": "Kenyatta National Hospital - Mental Health Unit",
        "address": "Hospital Road, Upper Hill, Nairobi",
        "phone": "+254 20 272 6300",
        "city": "Nairobi",
        "lat": -1.3001,
        "lng": 36.8065,
        "services": "Psychiatric consultations, crisis care, therapy referrals",
    },
    {
        "name": "Befrienders Kenya - Nairobi",
        "address": "Mayfair Suites, Westlands, Nairobi",
        "phone": "1199",
        "city": "Nairobi",
        "lat": -1.2647,
        "lng": 36.8030,
        "services": "Befriending, suicide prevention, walk-in support",
    },
    {
        "name": "Coast General Teaching & Referral Hospital",
        "address": "Jomo Kenyatta Avenue, Mombasa",
        "phone": "+254 41 222 5001",
        "city": "Mombasa",
        "lat": -4.0538,
        "lng": 39.6682,
        "services": "Mental health outpatient services, counseling",
    },
]

CHALLENGES: list[dict] = [
    {
        "title": "Try a 5-minute gratitude journal",
        "description": "Write down three things you are thankful for today.",
        "icon": "trophy",
    },
    {
        "title": "Take a 10-minute walk",
        "description": "Fresh air and movement — a natural mood booster.",
        "icon": "walk",
    },
    {
        "title": "Drink 6 glasses of water",
        "description": "Hydration quietly helps energy and focus.",
        "icon": "water",
    },
    {
        "title": "Say something kind to someone",
        "description": "A compliment or thank-you message. Kindness is contagious.",
        "icon": "heart",
    },
    {
        "title": "Ten slow breaths before bed",
        "description": "Wind down your nervous system for a restful night.",
        "icon": "moon",
    },
]


def seed_challenges(db: Session) -> int:
    """Insert missing daily challenges. Returns how many were added."""
    added = 0
    for data in CHALLENGES:
        exists = db.query(DailyChallenge).filter(DailyChallenge.title == data["title"]).first()
        if exists:
            continue
        db.add(DailyChallenge(**data))
        added += 1
    if added:
        db.commit()
    return added


def seed_resources(db: Session) -> int:
    """Insert missing wellness resources. Returns how many were added."""
    added = 0
    for data in RESOURCES:
        exists = db.query(Resource).filter(Resource.title == data["title"]).first()
        if exists:
            continue
        db.add(Resource(**data))
        added += 1
    if added:
        db.commit()
    return added


ADMIN_EMAIL = "admin@mindcare.app"
ADMIN_PASSWORD = "AdminPass123!"  # change immediately in any shared environment


def seed_admin(db: Session) -> bool:
    """Create the first admin account (skipped if the email already exists)."""
    if user_repository.get_by_email(db, ADMIN_EMAIL) is not None:
        return False
    user = user_repository.create(
        db,
        email=ADMIN_EMAIL,
        hashed_password=security.hash_password(ADMIN_PASSWORD),
        first_name="MindCare",
        last_name="Admin",
    )
    user.role = "admin"
    db.commit()
    return True


def seed_helplines(db: Session) -> int:
    """Insert missing helplines. Returns how many were added."""
    added = 0
    for data in HELPLINES:
        exists = db.query(Helpline).filter(Helpline.name == data["name"]).first()
        if exists:
            continue
        db.add(Helpline(**data))
        added += 1
    if added:
        db.commit()
    return added


def seed_centers(db: Session) -> int:
    """Insert missing support centers. Returns how many were added."""
    added = 0
    for data in SUPPORT_CENTERS:
        exists = db.query(SupportCenter).filter(SupportCenter.name == data["name"]).first()
        if exists:
            continue
        db.add(SupportCenter(**data))
        added += 1
    if added:
        db.commit()
    return added


def main() -> None:
    db = SessionLocal()
    try:
        exercises_added = seed_exercises(db)
        resources_added = seed_resources(db)
        challenges_added = seed_challenges(db)
        helplines_added = seed_helplines(db)
        centers_added = seed_centers(db)
        admin_created = seed_admin(db)
        print(
            f"Seed complete: {exercises_added} exercises, "
            f"{resources_added} resources, {challenges_added} challenges, "
            f"{helplines_added} helplines, {centers_added} support centers, "
            f"admin created: {admin_created} ({ADMIN_EMAIL} / {ADMIN_PASSWORD})."
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
