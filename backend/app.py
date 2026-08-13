"""
Backend API (punkt 53 i 55 Game Planu: "Frontend nie powinien samodzielnie
decydować o świecie" — cała logika żyje w football_engine, Flask tylko ją
wystawia).

Stan gry trzymamy na razie w jednym globalnym obiekcie w pamięci procesu —
to świadome uproszczenie Etapu 8 (UI). Prawdziwy, wieloosobowy zapis gry
(save slots, punkt 56) to Etap 9 i osobno zbuduje warstwę trwałości nad
tymi samymi klasami silnika, bez zmiany ich samych.

Uruchomienie lokalne:
    pip install -r requirements.txt
    python backend/app.py
Frontend jest serwowany z tego samego originu (frontend/), więc nie
potrzeba CORS w trakcie developmentu.
"""

from __future__ import annotations

import os
import random
import sys

from flask import Flask, jsonify, request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from football_engine.career.attributes import Attributes
from football_engine.career.player import Player
from football_engine.career.position import Position
from football_engine.club.squad import select_matchday_squad
from football_engine.season.season_engine import SeasonEngine
from football_engine.season.standings import build_table
from football_engine.time_engine import GameCalendar
from football_engine.world.club import Club
from football_engine.world.league import League

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")

_CLUB_NAMES = [
    ("Legia Warszawa", 78), ("Lech Poznań", 76), ("Raków Częstochowa", 74),
    ("Jagiellonia Białystok", 70), ("Pogoń Szczecin", 68), ("Górnik Zabrze", 60),
    ("Widzew Łódź", 58), ("Cracovia", 62),
]

_FORMATION_POSITIONS = [
    Position.GK, Position.CB, Position.CB, Position.LB, Position.RB,
    Position.CDM, Position.CM, Position.CAM, Position.LW, Position.RW, Position.ST,
]


def _make_npc(position: Position, base: int, rng: random.Random) -> Player:
    base = max(35, min(90, base + rng.randint(-6, 6)))
    gk_base = base if position == Position.GK else 1
    attrs = Attributes(
        pace=base, acceleration=base, dribbling=base, ball_control=base,
        passing=base, vision=base, technique=base, positioning=base,
        strength=base, stamina=base, finishing=base, shot_power=base, heading=base,
        tackling=base, marking=base,
        reflexes=gk_base, handling=gk_base, diving=gk_base, kicking=gk_base,
    )
    return Player("Zawodnik", f"({position.value})", rng.randint(20, 32), "Polska",
                  position, attrs, potential=min(99, base + 8))


class GameState:
    """Cały stan jednej kariery — jedna instancja globalna (patrz docstring modułu)."""

    def __init__(self) -> None:
        self.rng = random.Random()
        self.player: Player | None = None
        self.player_club: Club | None = None
        self.league: League | None = None
        self.season: SeasonEngine | None = None
        self.calendar: GameCalendar | None = None

    def start_new_career(self, first_name: str, last_name: str, position_str: str, country: str) -> None:
        position = Position(position_str)
        attrs = Attributes(
            pace=58, acceleration=58, dribbling=54, ball_control=52,
            passing=48, vision=45, technique=52, positioning=50,
            strength=50, stamina=58, finishing=52, shot_power=50, heading=48,
            tackling=35, marking=32,
            reflexes=58 if position == Position.GK else 1,
            handling=58 if position == Position.GK else 1,
            diving=58 if position == Position.GK else 1,
            kicking=58 if position == Position.GK else 1,
        )
        self.player = Player(first_name, last_name, 17, country, position, attrs, potential=82)

        clubs = [Club(name, "Polska", strength) for name, strength in _CLUB_NAMES]
        for club in clubs:
            for pos in _FORMATION_POSITIONS:
                club.add_player(_make_npc(pos, club.strength, self.rng))
            for _ in range(4):  # kilku zmienników do ławki
                pos = self.rng.choice(_FORMATION_POSITIONS)
                club.add_player(_make_npc(pos, club.strength - 8, self.rng))

        self.player_club = clubs[0]  # start w najsłabszym dostępnym wariancie: pierwszy klub listy
        self.player_club.add_player(self.player)

        self.league = League("Ekstraklasa", "Polska", clubs)
        self.calendar = GameCalendar(start_season="2026/27")
        self.season = SeasonEngine(self.league, rng=self.rng)

    def next_fixture_for_player_club(self):
        if self.season.is_finished():
            return None
        for fixture in self.season.get_fixtures(self.season.current_matchday):
            if fixture.home.id == self.player_club.id or fixture.away.id == self.player_club.id:
                return fixture
        return None

    def to_state_dict(self) -> dict:
        table = build_table(self.league)
        player_position = next(
            (row.position for row in table if row.club.id == self.player_club.id), None
        )
        fixture = self.next_fixture_for_player_club()
        selection = select_matchday_squad(self.player_club)
        in_starting_xi = any(p.id == self.player.id for p in selection.starting_xi)
        in_bench = any(p.id == self.player.id for p in selection.bench)

        return {
            "player": {
                "fullName": self.player.full_name,
                "age": self.player.age,
                "position": self.player.position.value,
                "ovr": self.player.ovr,
                "potential": self.player.potential,
                "form": self.player.form,
                "condition": self.player.condition,
                "isInjured": self.player.is_injured,
                "squadStatus": "starting_xi" if in_starting_xi else ("bench" if in_bench else "out_of_squad"),
            },
            "club": {
                "name": self.player_club.name,
                "strength": self.player_club.strength,
                "leaguePosition": player_position,
            },
            "season": self.calendar.season,
            "matchday": self.season.current_matchday,
            "totalMatchdays": self.season.total_matchdays,
            "isSeasonFinished": self.season.is_finished(),
            "nextFixture": None if fixture is None else {
                "home": fixture.home.name,
                "away": fixture.away.name,
                "isHome": fixture.home.id == self.player_club.id,
            },
        }


GAME = GameState()


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/api/career/create", methods=["POST"])
def create_career():
    data = request.get_json(force=True) or {}
    GAME.start_new_career(
        first_name=data.get("firstName", "Mateusz"),
        last_name=data.get("lastName", "Kowalski"),
        position_str=data.get("position", "ST"),
        country=data.get("country", "Polska"),
    )
    return jsonify(GAME.to_state_dict())


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "FPS Football Player", "careerActive": GAME.player is not None})


@app.route("/api/state")
def get_state():
    if GAME.player is None:
        return jsonify({"error": "Brak aktywnej kariery — najpierw POST /api/career/create"}), 404
    return jsonify(GAME.to_state_dict())


@app.route("/api/match/simulate", methods=["POST"])
def simulate_match_endpoint():
    if GAME.player is None:
        return jsonify({"error": "Brak aktywnej kariery"}), 404
    if GAME.season.is_finished():
        return jsonify({"error": "Sezon już się zakończył"}), 400

    fixture = GAME.next_fixture_for_player_club()
    results = GAME.season.simulate_matchday()

    player_result = None
    if fixture is not None:
        for r in results:
            if r.home.id == fixture.home.id and r.away.id == fixture.away.id:
                player_result = str(r)
                break

    # Bardzo uproszczony wpływ meczu na formę/kondycję gracza (pełna wersja
    # z realnymi minutami i oceną meczową dojdzie razem z interaktywnym
    # match engine w dalszych etapach).
    if not GAME.player.is_injured:
        GAME.player.play_match(minutes=90)
        GAME.player.apply_form_change(GAME.rng.choice([-6, -2, 2, 5, 8]))

    state = GAME.to_state_dict()
    state["lastMatchResult"] = player_result
    return jsonify(state)


@app.route("/api/table")
def get_table():
    if GAME.league is None:
        return jsonify({"error": "Brak aktywnej kariery"}), 404
    table = build_table(GAME.league)
    return jsonify([
        {
            "position": row.position,
            "club": row.club.name,
            "played": row.club.played,
            "points": row.club.points,
            "goalDifference": row.club.goal_difference,
            "isPlayerClub": row.club.id == GAME.player_club.id,
        }
        for row in table
    ])


@app.route("/api/squad")
def get_squad():
    if GAME.player_club is None:
        return jsonify({"error": "Brak aktywnej kariery"}), 404
    selection = select_matchday_squad(GAME.player_club)

    def serialize(players):
        return [
            {"fullName": p.full_name, "position": p.position.value, "ovr": p.ovr,
             "isUser": p.id == GAME.player.id}
            for p in players
        ]

    return jsonify({
        "startingXi": serialize(selection.starting_xi),
        "bench": serialize(selection.bench),
        "outOfSquad": serialize(selection.out_of_squad),
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
