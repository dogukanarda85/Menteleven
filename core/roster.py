"""Oturumdaki oyuncu kadrosu ve ölçüm geçmişi.

Tüm ekranlar aynı kayıtları kullanır: anket sonucu profilde, takım panelinde ve
değişim oklarında aynı anda görünür. Veriler oturum içinde tutulur (kalıcı değildir).
"""
from datetime import date, timedelta

import streamlit as st

from core.data import PLAYERS
from core.scoring import METRIC_ORDER, STATUS_PENDING, classify, reliability

# Demo oyuncular için bir hafta önceki ölçüm: önceki = bugünkü − değişim
DEMO_CHANGES = {
    "Emre Demir": {"motivation": 4, "energy": -2, "sleep": -5, "readiness": 1, "stress": -3, "fatigue": 2},
    "Arda Kaya": {"motivation": -3, "energy": 1, "sleep": 2, "readiness": -2, "stress": 4, "fatigue": 3},
    "Kerem Yılmaz": {"motivation": 2, "energy": 3, "sleep": 1, "readiness": 4, "stress": -5, "fatigue": -4},
    "Mert Akın": {"motivation": -9, "energy": -12, "sleep": -15, "readiness": -10, "stress": 14, "fatigue": 11},
    "Can Eren": {"motivation": -2, "energy": -6, "sleep": -8, "readiness": -4, "stress": 7, "fatigue": 9},
}


def _scores(player):
    return {m: player[m] for m in METRIC_ORDER}


def _seed_player(player):
    p = dict(player)
    now = _scores(p)
    change = DEMO_CHANGES.get(p["name"], {})
    prev = {m: max(0, min(100, now[m] - change.get(m, 0))) for m in METRIC_ORDER}
    today = date.today()
    p["history"] = [
        {"date": (today - timedelta(days=7)).isoformat(), "scores": prev, "demo": True},
        {"date": today.isoformat(), "scores": now, "demo": True},
    ]
    p["status"] = classify(now)
    p["reliability"], p["reliability_flags"] = "iyi", []
    return p


def get_roster():
    if "roster" not in st.session_state:
        st.session_state.roster = [_seed_player(p) for p in PLAYERS]
    return st.session_state.roster


def active_roster():
    return [p for p in get_roster() if p.get("status") != STATUS_PENDING]


def apply_survey(player, scores, answers):
    """Anket sonucunu oyuncuya işler, geçmişe ekler ve kadroda günceller."""
    level, flags = reliability(answers)
    player.update(scores)
    player["reliability"], player["reliability_flags"] = level, flags
    player["status"] = classify(scores, answers)
    history = player.setdefault("history", [])
    history.append({"date": date.today().isoformat(), "scores": dict(scores), "demo": False})

    roster = get_roster()
    for i, p in enumerate(roster):
        if p["name"] == player["name"]:
            roster[i] = player
            break
    else:
        roster.append(player)
    return player


def previous_scores(player):
    history = player.get("history") or []
    return history[-2]["scores"] if len(history) >= 2 else None
