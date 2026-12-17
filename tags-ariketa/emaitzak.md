# Etiketak (tags) — Emaitzak, review-a eta demo-a

## 4. urratsa — Review-a (10 min)

### Espezifikazioa betetzen du?

- [x] `POST /tickets` eta `PATCH /tickets/{id}` endpoint-ek `tags: list[str]` onartzen dute.
- [x] `POST`-ean `tags` bidaltzen ez bada, `[]` izango da (`default_factory=list`).
- [x] `PATCH`-ean `tags` bidaltzen bada, zerrenda osoa ordezten du; bidaltzen ez bada, ez da aldatzen (`model_dump(exclude_unset=True)`). `tags: null` → `422`.
- [x] `GET /tickets?tag=...` iragazten du eta `status`/`priority` iragazkiekin konbinatzen da.
- [x] `tag` iragazki-parametroa ere normalizatzen da (`strip().lower()`).
- [x] Gehienez 5 etiketa → 6 = `422`.
- [x] Etiketa bakoitzak 1–30 karaktere → hutsa edo 31 = `422`; 30 onartuta.
- [x] Minuskulaz eta espazioak kenduta: `" BUG "` → `"bug"`.
- [x] Bikoiztuak kenduta: `["bug", "BUG"]` → `["bug"]`.

### Probak daude? Berde?

- `tags-ariketa/tests/test_tags.py`: 13 test-funtzio (16 kasu parametrizatuekin), gutxienez eskatutako 8 eszenarioak estaltzen dituzte.
- Emaitza: `pytest -q` → **47 passed** (tagetakoak: **16 passed**). Berde.
- `ruff check`: aldatu diren fitxategi berriek eta `test_tags.py`-k dena pasa dute. `app/services.py`-n lehendik zegoen `except:` huts bat dago (`delete_ticket`, E722); ez da ariketaren aldaketarekin sortu eta ez da ukitu diff-a txikia mantentzeko.
- Oharra: `pytest`-ek `testpaths`-i buruzko abisua ematen du `tests/` karpeta `tags-ariketa/tests/`-era mugituta dagoelako; hala ere, probak aurkitzen eta pasatzen ditu.

### Etiketak normalizatzen dira?

Bai. `app/schemas.py`-ko `normalize_tags` funtzioak `strip().lower()` egiten du, hutsak eta 30 karaktere baino gehiagokoak baztertzen ditu, ordena mantenduz bikoiztuak kentzen ditu eta 5 baino gehiago badira `ValueError` jaurtitzen du (Pydantic-ek `422` bihurtzen du). `POST` eta `PATCH` bietan aplikatzen da `@field_validator("tags", mode="before")` bidez.

### Iragazketa ondo funtzionatzen du?

Bai. `GET /tickets?tag=...`-ek `tag` normalizatuta pasatzen dio zerbitzuari; `list_tickets`-ek `status`/`priority` SQL iragazkiak aplikatu ondoren etiketa Python aldean egiaztatzen du (`tag in ticket.tags`). Konbinazioa `status`/`priority`/`tag` guztiekin probatuta dago. Existitzen ez den etiketa → zerrenda hutsa (`[]`).

### Diff-a txikia da?

Bai. Aplikazio-kodea: 4 fitxategi (`models.py`, `schemas.py`, `services.py`, `main.py`), ~51 lerro gehituta. Probak fitxategi berri batean, README-ren eguneraketa minimoa, eta dokumentazioa `tags-ariketa/` karpetan. Dependendentzia berririk ez da gehitu.

### Dokumentazioa eguneratuta?

- [x] `README.md`: etiketen deskribapena, endpoint taula (`tag` parametroa), adibidea eta balidazio-arauak eguneratuta.
- [x] OpenAPI (`/openapi.json`): `tag` query parametroa eta `TicketRead.tags` propietatea automatikoki agertzen dira (egiaztatuta: `True` / `True`).

## 5. urratsa — Demo (3–5 min)

1. **POST bat etiketekin** — `tags: ["BUG", " ordainketa "]` bidali eta erantzuna:
   - `201 Created`
   - `"tags": ["bug", "ordainketa"]` (normalizatuta)
2. **GET /tickets?tag=...** — `GET /tickets?tag=bug&status=open`:
   - `200 OK`
   - `[(1, "APIak 500 ematen du", ["bug", "ordainketa"])]`
   - Ez badago etiketarik (`?tag=ezdago`): `[]`.
3. **Proba bat berde** — `pytest -q tags-ariketa/tests/test_tags.py -v` → `16 passed` (edo `pytest -q` → `47 passed`). Gorri bat erakusteko: etiketa bat 31 karaktererekin bidali → `422`.
4. **Erabaki bat azaldu**:
   - **JSON zutabea**: `tickets.tags` zutabean gordetzen da (`default=list`, ez-nulla). Taula erlazionatu bat baino sinpleagoa didaktikarako; SQLite JSON onartzen du.
   - **Iragazketa**: `status`/`priority` SQL-n eta `tag` Python aldean, proiektuaren bolumen txikirako eramangarria eta argia.
   - **Balidazioa**: Pydantic `field_validator(mode="before")` batean zentralizatuta `normalize_tags` funtzioan; `PATCH`-ean `exclude_unset=True`-ek bereizten du "ez bidalia" (`[]`-tik eta `null`-tik).
5. **Zer ikasi dut**:
   - `mode="before"` balidatzaileek sarrera gordinaren gainean lan egiten dute (strip/lower/bikoiztuak) Pydantic-en tipo-egiaztapena baino lehen.
   - `exclude_unset=True` ezinbestekoa da `PATCH` partzialetan: `tags` ez bidaltzea eta `tags: []` bidaltzea ez dira gauza bera.
   - JSON zutabea erraza da, baina datu-bolumena handituko balitz `json_each` edo taula erlazionatu batera pasatzea komeniko litzateke.
   - Probak maiz exekutatzea (`pytest -q`) eta diff-a txikia mantentzea errazten du akatsak azkar aurkitzeko.

## Onarpen-checklista

- [x] `tags` onartzen da `POST`/`PATCH`-ean.
- [x] `GET /tickets?tag=...` funtzionatzen du (eta normalizatzen da).
- [x] Balidazioa: 5 gehienez, 1–30 karaktere, minuskula, bikoiztuak kenduta.
- [x] Gutxienez 6 proba berri (13 funtzio / 16 kasu).
- [x] Probak berde (`pytest -q`: 47 passed).
- [x] README/OpenAPI eguneratuta.
- [x] `AGENTS.md` eta `api-endpoint` skill-a erabilita (Pydantic v2, dependency injekzioa, diff txikia, dependentzia berririk ez).
- [x] AA erregistroa osatuta (dokumentu hau).
- [x] Demo prest (goian pausoz pauso).

## Autoebaluazioa

| Irizpidea | 1 | 2 | 3 | 4 | Ebidentzia |
|---|---|---|---|---|---|
| Espezifikazio betetzea | | | | x | `POST`/`PATCH` `tags`, lehenetsia `[]`, ordezkapena `PATCH`-ean, `?tag=` iragazkia, normalizazioa eta balidazio guztiak probatuta. |
| Testak eta kalitatea | | | | x | 13 test-funtzio berri (16 kasu), `pytest -q` 47 passed, ruff garbi fitxategi aldatuetan; E722 lehendik dagoena ez da ukitu. |
| Segurtasuna | | | x | | Sarrerak Pydantic bidez balidatzen dira, ez dago SQL injekziorik (iragazkia ORM/Python aldean), ez da sekreturik edo dependentzia berririk gehitu. Autentifikazioa ez dago baseline-aren eskumenetan. |
| Agentearen erabilera | | | | x | `AGENTS.md` eta `api-endpoint` skill-a jarraitu dira: plana `tags-ariketa/plan.md`-n, diff txikia, probak maiz exekutatuta. |
| Komunikazioa | | | | x | Aldaketak, erabakiak eta emaitzak euskaraz dokumentatuta, ebidentziekin eta demo gidoi argiarekin. |
