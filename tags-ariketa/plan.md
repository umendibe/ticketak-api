# Plana — Etiketak (tags) gehitzea

## 1. Aldatu beharreko fitxategiak

| Fitxategia | Aldaketa |
|---|---|
| `app/models.py` | `Ticket.tags` zutabea: `JSON`, `default=list`, `nullable=False` |
| `app/schemas.py` | `tags` eremua `TicketBase`, `TicketCreate` eta `TicketUpdate` eskemetan + balidazio/normalizazio logika |
| `app/services.py` | `update_ticket`: `tags: null` baztertu (422); `list_tickets`: `tag` iragazkia |
| `app/main.py` | `GET /tickets`-en `tag: str | None = None` query parametroa, normalizatuta |
| `tests/test_tags.py` (berria) | Etiketen probak (lehendik dauden testak ez dira ukitzen) |

`seed.py` ez da derrigorrezkoa; aukeran, etiketa sintetikoak gehitu ahal zaizkie seed-eko tixket batzuei.

## 2. Nola gordeko dira etiketak

**JSON zutabea** `tickets` taulan (ez taula erlazionatu bat):

- `tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)`
- SQLitek JSON onartzen du, eta proiektua didaktikoa denez, errazagoa da mantenitzen taula osagarri bat baino.
- Oharra: existitzen den `tickets.db` fitxategiak ez du zutabe berria izango. Ez dago Alembic-ik; probetarako eta tokiko garapenerako `python seed.py --reset` beharko da (datu-basea ezabatzen du — esan aurretik baieztatuko nizuke martxan jartzean).

## 3. Balidazioa eta normalizazioa (`schemas.py`)

Funtzio txiki bat, `normalize_tags` izenekoa, `@field_validator("tags", mode="before")`-etik deitua:

1. Etiketa bakoitza: `strip().lower()`.
2. Hutsa edo 1–30 karaktereetatik kanpo → balidazio-errorea (422).
3. Bikoiztuak kentzen dira ordena mantenduz (`["bug", "BUG"] → ["bug"]`).
4. Emaitza 5 baino gehiago bada → 422.

- `TicketCreate`: `tags: list[str] = Field(default_factory=list)` → ez bada bidaltzen, `[]`.
- `TicketUpdate`: `tags: list[str] | None = None`. `model_dump(exclude_unset=True)`-ek bereizten du "ez bidalia" eta `[]`. `null` bidaltzen bada, `services.update_ticket`-ek 422 itzultzen du (beste eremu ez-nullableekin koherentea).
- `TicketRead` `TicketBase`-tik oinordetzen du, beraz `tags` automatikoki agertzen da erantzunean.

## 4. Iragazketa (`GET /tickets?tag=...`)

- `main.py`-n `tag: str | None = None` query parametroa hartu; zerbitzura normalizatuta pasatu (`strip().lower()`). Hutsa bada (`?tag=   `), ez da iragazkirik aplikatzen.
- `list_tickets`-en: `status` eta `priority` iragazkiak SQL-n geratzen dira; `tag` iragazkia emaitzetan Python aldean aplikatzen da (`tag in ticket.tags`), SQLite JSON zutabeekin eramangarria eta sinplea delako. Datu-bolumen txikirako egokia; handiagoa balitz, `json_each`-era pasako litzateke.
- Konbinagarria: `GET /tickets?tag=bug&status=open` → bi baldintzak betetzen dituzten ticketak.

## 5. Proba berriak (`tests/test_tags.py`)

- **POST**: tags bidali gabe → `[]`.
- **POST**: `["BUG", " ordainketa "]` → `["bug", "ordainketa"]` (minuskulak + espazioak kenduta).
- **POST**: `["bug", "BUG"]` → `["bug"]` (bikoiztuak kenduta).
- **POST balidazioa (422)**: 6 etiketa; etiketa hutsa (`""`, `"   "`); 31 karaktere; 30 karaktere onartzen da.
- **PATCH**: tags bidaltzen denean zerrenda osoa ordezten du; bidaltzen ez denean ez da aldatzen; `[]`-rekin garbitzen du; `null` → 422.
- **GET iragazketa**: `?tag=bug` (eta `"?tag= BUG "` normalizatuta) iragazten du; `status`/`priority`-rekin konbinatzen da.
- **TicketRead**: erantzunean `tags` eremua agertzen da.

## Egiaztapena

Amaitzean: `pytest -q` eta `ruff check .`.
