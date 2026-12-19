"""Deterministic UUIDs.

So a pre-authored pool and a user's later subject selection resolve to the *same* subject
and topic ids — the app then shows seeded topics as playable and everything lines up without
per-user cloning.
"""
import uuid

NAMESPACE = uuid.UUID("5f2b1c9a-8e4d-4a7b-9c3f-1d2e3a4b5c6d")


def subject_id_for(name: str, year_group: str, exam_board: str) -> str:
    return str(uuid.uuid5(NAMESPACE, f"subject|{name}|{year_group}|{exam_board}"))


def topic_id_for(subject_id: str, topic_name: str) -> str:
    return str(uuid.uuid5(NAMESPACE, f"topic|{subject_id}|{topic_name}"))
