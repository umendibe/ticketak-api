# ticketak-api

Laguntza-txartelen kudeaketarako API didaktikoa: **FastAPI + SQLite + pytest**.

Proiektu hau DAW 2. mailako AA tailerrerako starter repo-a da. Baseline-ak ticketen CRUD-a, egoera-aldaketak eta iragazketak lantzen ditu. **Etiketak (tags) ez daude** baseline honetan.

## Azkar hasteko

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

python -m pip install -e ".[dev]"
python seed.py --reset
uvicorn app.main:app --reload
```

- APIa: <http://127.0.0.1:8000>
- APIa probatzeko web interfazea: <http://127.0.0.1:8000/ui/>
- Dokumentazio interaktiboa: <http://127.0.0.1:8000/docs>
- Osasun-egiaztapena: <http://127.0.0.1:8000/health>

## Web interfazea

`/ui/` bidean APIa eskuz probatzeko orri bat dago (HTML/CSS/JS hutsa, build
urratsik eta kanpoko dependentziarik gabe):

- Ticketak sortu, zerrendatu eta ezabatu.
- `q` bidez bilatu (titulua eta deskribapena) eta `status`/`priority`
  iragazkiekin konbinatu.
- Egoera aldatu `PATCH` bidez: APIak `422` itzultzen badu, mezua pantailan
  agertzen da.
- Behealdeko panelean azken API deien metodoa, URLa, kodea eta gorputza
  ikusten dira.

> **Oharra:** UIa FastAPI berak zerbitzatzen du. Ez ireki
> `app/static/index.html` zuzenean (`file://`) ez eta beste zerbitzari
> estatiko batekin (adibidez Live Server): orduan `POST /tickets` ez da
> FastAPIra iristen eta `405 Method Not Allowed` jasoko duzu. Erabili
> <http://127.0.0.1:8000/ui/>.

## Endpointak

| Metodoa | Bidea | Deskribapena |
|---|---|---|
| `GET` | `/health` | Zerbitzuaren egoera |
| `POST` | `/tickets` | Ticket berria sortu (`201`) |
| `GET` | `/tickets?q=&status=&priority=` | Ticketak zerrendatu, bilatu eta iragazi |
| `GET` | `/tickets/{id}` | Ticket bat lortu (`404` ez bada) |
| `PATCH` | `/tickets/{id}` | Eremu batzuk eguneratu |
| `DELETE` | `/tickets/{id}` | Ticket-a ezabatu (`204`) |

### Adibidea

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "title": "APIak 500 ematen du",
    "description": "Ordainketa egitean errore orokorra itzultzen da.",
    "status": "open",
    "priority": "urgent",
    "assignee": "ane"
  }'
```

```bash
curl "http://127.0.0.1:8000/tickets?status=open&priority=urgent"
```

## Egoera-aldaketak

| Unetik | Nora | Baimenduta |
|---|---|---|
| `open` | `in_progress` | Bai |
| `in_progress` | `blocked` | Bai |
| `in_progress` | `closed` | Bai |
| `blocked` | `in_progress` | Bai |
| `closed` | `open` | Bai (berriz ireki) |
| Besteak | | Ez (`422`) |

Egoera bera ezartzea ez da errorea.

## Proiektuaren egitura

```
ticketak-api/
├── app/
│   ├── main.py        # FastAPI aplikazioa
│   ├── models.py      # SQLAlchemy modeloak
│   ├── schemas.py     # Pydantic eskemak
│   ├── services.py    # negozio-logika
│   ├── db.py          # datu-basearen konexioa
│   └── static/        # APIa probatzeko web interfazea (`/ui/`)
├── tests/
│   ├── conftest.py
│   ├── test_tickets.py
│   └── test_services.py
├── seed.py
├── AGENTS.md
└── pyproject.toml
```

## Probak

```bash
pytest -q
```

Proba bakoitzak SQLite memoria-barneko datu-basea erabiltzen du; ez du `tickets.db` fitxategia ukitzen.

## Datu sintetikoak

```bash
python seed.py          # datuak txertatu (lehendik badaude, ez du ezer egiten)
python seed.py --reset  # datu-basea ezabatu eta berriz sortu
```

## Oharrak

- Baseline-an **ez dago etiketarik**.
- Datu guztiak sintetikoak dira. Ez erabili bezero errealen daturik.
- `AGENTS.md` fitxategiak agentearentzako arauak ditu.
