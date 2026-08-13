# FPS Football Player — Render

Ten wariant jest przygotowany do wdrożenia jako pojedynczy Render Web Service.

## Najprościej przez Blueprint

1. Wgraj wszystkie pliki z tego projektu do głównego katalogu repozytorium GitHub.
2. W Render wybierz **New → Blueprint**.
3. Wskaż repozytorium.
4. Render odczyta `render.yaml`.
5. Po deployu otwórz adres usługi — `/` jest już stroną gry.

## Ręcznie

- Runtime: Python
- Build: `pip install -r requirements.txt`
- Start: `gunicorn --bind 0.0.0.0:$PORT backend.app:app`
- Health check: `/api/health`

## Ważne

Nie uruchamiaj `python backend/app.py` jako komendy Render. Wariant produkcyjny używa Gunicorna i portu `$PORT` nadawanego przez Render.

Jeżeli korzystasz z istniejącej usługi Render, wystarczy podłączyć repozytorium i ustawić start command jak wyżej. Nie trzeba tworzyć drugiego serwisu.

## Lokalnie

```bash
pip install -r requirements.txt
python server.py
```

Następnie otwórz `http://127.0.0.1:5000`.
