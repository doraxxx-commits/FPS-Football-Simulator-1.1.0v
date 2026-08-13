# FPS Football Player — Football Engine

Mobilny football career simulator (gracz przeżywa karierę JEDNEGO
piłkarza, nie zarządza klubem), budowany od zera zgodnie z Game Planem 1.0.
Architektura (punkt 53): silnik świata w Pythonie (`football_engine/`),
Flask (`backend/`) wystawia go przez REST API, frontend HTML/CSS/JS
(`frontend/`) renderuje mobilny interfejs.

## Status: Etap 8 / 10 ✅ — UI podłączone do silnika i realnie działa

Wszystkie poprzednie etapy (silnik sezonu, zawodnik, klub, transfery,
świat lig, puchary, reprezentacja) są gotowe i przetestowane. Etap 8 dodał
warstwę Flask + frontend, które faktycznie z nich korzystają — to pierwszy
moment, w którym całość jest grywalna w przeglądarce, choć jeszcze bardzo
okrojona (patrz "Świadome uproszczenia" niżej).

### Uruchomienie

```bash
pip install -r requirements.txt
python backend/app.py
# http://127.0.0.1:5000 (najlepiej w widoku mobilnym przeglądarki)
```

Backend serwuje frontend z tego samego originu — brak problemów z CORS.
Pod Render: jeden serwis Python wystarczy, `requirements.txt` jest w
katalogu głównym repo.

Demówki poszczególnych etapów silnika (bez UI, czysty Python):

```bash
python demo.py             # Etap 1: sezon ligowy
python demo_player.py      # Etap 2: zawodnik — trening, mecze, kontuzje, rozwój
python demo_club.py        # Etap 3: skład, trener, rywalizacja o pozycję
python demo_transfers.py   # Etap 4: okna, AI klubów, negocjacje, wypożyczenia
python demo_world.py       # Etap 5: wiele lig, awanse/spadki, ewolucja siły klubów
python demo_cups.py        # Etap 6: Puchar Polski + kwalifikacja i puchary europejskie
python demo_national.py    # Etap 7: powołania, mecz reprezentacji, mini-EURO
```

## Roadmapa (zgodnie z Game Planem, punkt 66)

1. ✅ Silnik: czas + sezony + mecze + tabela
2. ✅ Zawodnik: OVR + atrybuty + forma + kondycja + kontuzje
3. ✅ Klub: skład + trener + rywalizacja + pierwszy skład
4. ✅ Transfery: okna + AI + oferty + negocjacje + wypożyczenia
5. ✅ Świat: inne ligi + transfery + awanse/spadki
6. ✅ Puchary: Puchar Polski + Europa + Liga Mistrzów
7. ✅ Reprezentacja: U19 → U21 → senior → EURO → MŚ
8. ✅ UI: frontend HTML/JS ↔ Flask API (PWA/Capacitor to naturalny następny krok)
9. ⬜ System zapisu: pełny zapis kariery (save slots)
10. ⬜ Polish: animacje, dźwięki, newsy, balans

## Co zbudowano w każdym etapie

**Etap 1 — silnik.** `world/club.py`, `world/league.py` (jednostki świata);
`season/fixtures.py` (prawdziwy terminarz, podwójny "każdy z każdym",
metoda circle — nie losowanie kolejnego meczu); `match/simulation.py`
(wynik meczu z rozkładu Poissona: siła drużyny + przewaga boiska);
`season/season_engine.py` (`SeasonEngine` — kolejka-po-kolejce albo cały
sezon naraz, bez losowania wyniku sezonu z góry); `time_engine.py`
(`GameCalendar`).

**Etap 2 — zawodnik.** `career/position.py` (12 pozycji); `career/attributes.py`
(19 atrybutów, OVR jako ważona średnia zależna od pozycji);
`career/player.py` (`Player`: OVR zawsze liczone na bieżąco z atrybutów,
potencjał, forma, kondycja, kontuzja); `career/injury.py` (ryzyko kontuzji
rośnie ze spadkiem kondycji, nie jest czysto losowe); `career/training.py`
(5 kategorii treningu, każda rusza inne atrybuty); `career/development.py`
(rozwój sezonowy: szybki wzrost do 23 lat, plateau 24-29, spadek od 30).

**Etap 3 — klub.** `club/manager.py` (`Manager`: zaufanie do zawodnika
NIEZALEŻNE od OVR, preferencje młodzi/doświadczeni); `club/squad.py`
(`selection_score` = OVR+forma+kondycja+zaufanie+preferencja trenera;
`select_matchday_squad` — 11+ławka+poza kadrą per pozycja formacji;
`describe_position_battle` — komunikat o rywalizacji o miejsce);
`world/club.py` rozszerzony o `squad`, `manager`,
`recalculate_strength_from_squad()`.

**Etap 4 — transfery.** `time_engine.GameCalendar` z realną datą;
`transfer/window.py` (okna: lipiec-sierpień, styczeń); `transfer/valuation.py`
(wycena z OVR wykładniczo + wiek + potencjał); `transfer/offer.py`
(`negotiate_transfer` — oferta→kontrpropozycja→akceptacja/zerwanie, do 3
rund); `transfer/ai.py` (`identify_club_needs` — braki w składzie ORAZ
starzejący się liderzy; `find_transfer_target` — wiek 18-27, w budżecie;
`run_transfer_window`); `transfer/loan.py` (wypożyczenia z opcją wykupu).

**Etap 5 — świat.** `world/league_system.py` (`LeagueSystem` — piramida lig,
`apply_promotion_relegation` na podstawie końcowej tabeli); `world/world_engine.py`
(`WorldEngine` — rozgrywa WSZYSTKIE ligi naraz, stosuje awanse/spadki,
przelicza siłę każdego klubu z jego składu, przechodzi do kolejnego sezonu).

**Etap 6 — puchary.** `cup/bracket.py` (`draw_round` — losowanie przed KAŻDĄ
rundą, nie sztywna drabinka); `cup/cup_engine.py` (`CupEngine` — jednomeczowe
lub dwumeczowe rundy, remis rozstrzyga ważone losowanie wg siły drużyn);
`cup/qualification.py` (`get_european_qualifiers` z tabeli ligowej).

**Etap 7 — reprezentacja.** `national/national_team.py` (`NationalTeam` —
celowo powiela kształt `Club`, żeby reużyć `match.simulation` i
`club/squad.py` bez zmian w nich); `national/callup.py` (`call_up_squad` —
limit wieku per szczebel, bez wymuszania sztywnej progresji U19→U21→SENIOR);
`national/tournament.py` (`InternationalTournament` — grupy, nowy
`generate_single_round_robin`, + faza pucharowa reużywająca `CupEngine`).

**Etap 8 — UI.** `backend/app.py` (Flask: `POST /api/career/create`,
`POST /api/match/simulate`, `GET /api/table`, `GET /api/squad`, `GET /api/state`
— cała logika w silniku, Flask tylko ją wystawia, punkt 55); `frontend/`
(ekran tworzenia zawodnika, HOME z kartą zawodnika/paskami formy i
kondycji/biletem meczowym jako sygnaturowym elementem UI, zakładki
KLUB/ŚWIAT/PROFIL, dolne menu); `frontend/manifest.json` (przygotowanie
pod PWA).

## Świadome uproszczenia (i gdzie zostaną rozbudowane)

- **Mecz jest wynikiem statystycznym (Poisson), nie akcja-po-akcji** —
  interaktywny match engine z decyzjami gracza (punkty 30-32) to
  naturalne rozszerzenie `match/simulation.py`, jeszcze nie zbudowane.
  Backend na razie aktualizuje formę/kondycję gracza bardzo uproszczoną
  heurystyką zamiast prawdziwych minut/oceny meczowej.
- **Terminarz obsługuje tylko parzystą liczbę drużyn** — brak "wolnego
  losu" (bye) dla nieparzystych lig/grup.
- **Trener klubu nie jest automatycznie zmieniany przez AI** po słabym
  sezonie/spadku (punkt 59 wspomina o tym szerzej) — `Manager` pozostaje
  przypisany ręcznie.
- **`WorldEngine.simulate_full_season()` nie wywołuje jeszcze sezonowego
  rozwoju zawodników** (Etap 2) — wymaga śledzenia minut rozegranych przez
  każdego zawodnika, co dojdzie razem z pełną integracją warstwy kariery
  nad silnikiem świata.
- **Stan gry w Etapie 8 to JEDEN globalny obiekt w pamięci procesu**
  (`GAME` w `backend/app.py`) — brak wielu użytkowników i trwałości
  między restartami. To celowo zostawione dla Etapu 9 (save slots), który
  doda warstwę trwałości nad tymi samymi klasami silnika, bez zmiany ich
  samych.
- **Dolne menu ma 4 zakładki zamiast 5** (punkt 43) — brakuje KARIERA
  (historia sezonów, trofea), bo nie ma jeszcze danych wielosezonowych do
  pokazania; wraca razem z Etapem 9.
- **Import `Club`/`League`/`NationalTeam` w kilku modułach jest pod
  `TYPE_CHECKING`** (np. `season/fixtures.py`, `season/standings.py`,
  `match/simulation.py`) — konieczne, żeby `football_engine.world` (który
  od Etapu 5 importuje `WorldEngine`, a ten `SeasonEngine`) nie tworzył
  cyklu importów. Zasada na przyszłość: moduł potrzebujący cudzej klasy
  WYŁĄCZNIE do podpowiedzi typów importuje ją pod `TYPE_CHECKING`.

## Struktura projektu

```
football_engine/
├── time_engine.py                # GameCalendar
├── world/
│   ├── club.py                    # Club
│   ├── league.py                  # League
│   ├── league_system.py           # LeagueSystem, apply_promotion_relegation
│   └── world_engine.py            # WorldEngine
├── match/simulation.py            # simulate_match (Poisson)
├── season/
│   ├── fixtures.py                 # generate_double_round_robin, generate_single_round_robin
│   ├── standings.py                # build_table, print_table
│   └── season_engine.py            # SeasonEngine
├── career/
│   ├── position.py, attributes.py, player.py
│   ├── injury.py, training.py, development.py
├── club/
│   ├── manager.py                  # Manager, ManagerPreference
│   └── squad.py                    # select_matchday_squad, describe_position_battle
├── transfer/
│   ├── window.py, valuation.py, offer.py, ai.py, loan.py
├── cup/
│   ├── bracket.py, cup_engine.py, qualification.py
└── national/
    ├── national_team.py, callup.py, tournament.py

backend/app.py         # Flask API (Etap 8)
frontend/               # index.html, style.css, app.js, manifest.json (Etap 8)
requirements.txt
demo.py, demo_player.py, demo_club.py, demo_transfers.py,
demo_world.py, demo_cups.py, demo_national.py   # demówki Etap 1-7
```

## Render — szybkie wdrożenie

Projekt jest przygotowany jako pojedynczy Python Web Service.

### Wariant automatyczny
1. Wgraj zawartość repozytorium do GitHub.
2. W Render wybierz **New → Blueprint** i wskaż repozytorium.
3. Render odczyta `render.yaml` i sam ustawi build, start oraz health check.

### Wariant ręczny
- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn --bind 0.0.0.0:$PORT backend.app:app`
- Health Check Path: `/api/health`

Po wdrożeniu główny adres usługi otwiera grę. Nie trzeba dodawać `/web/`.

### Lokalnie
`python server.py` uruchamia serwer na `http://127.0.0.1:5000`.
