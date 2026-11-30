# E3 — Ticketen bilaketa: TDD erregistroa

- **Data:** 2026-11-30
- **Helburua:** `GET /tickets?q=...` bilaketak titulua eta deskribapena
  aztertzea, maiuskulak/minuskulak bereizi gabe, `%` eta `_` literaltzat
  hartuta.
- **Ingurunea:** Python 3.14.7, FastAPI, SQLAlchemy 2.1.9, SQLite (`sqlite://`),
  pytest 8.4.2.

## 1. Iterazio-taula

| Iterazioa | Zer aldatu da? | Testak gorri/berde | Denbora |
|---|---|---|---|
| 1 | `tests/test_bilaketa.py` idatzi: 8 test funtzio, 9 kasu (`q` hutsa parametrizatuta). Ertz-kasuak: `%`, `_`, zuriuneak, `q` hutsa, emaitzarik gabea, `status` konbinatua. | **7 gorri / 2 berde**: `q` parametroa oraindik ez zegoen, FastAPI-k isilpean baztertzen zuen eta ticket guztiak itzultzen zituen. `q=""` eta `q="   "` kasuak "berde" pasa ziren iragazkirik ez zegoelako (sasi-berdea). | ~15 min (estimazioa) |
| 2 | `q` inplementatu: `services.list_tickets`-i `q` gehitu, `strip()`, hutsa bada iragazkirik ez, bestela `title OR description` `icontains(..., autoescape=True)`-ekin. `main.list_tickets`-ek `q` pasatzen du. | **32/32 berde** (9 bilaketa-kasu berriak barne). | ~10 min (estimazioa) |
| 3 | Refactor: bilaketa-baldintza `_search_condition(term)` funtzio txikian atera (`ColumnElement[bool]` mota, docstring laburra). Estaldura neurtu. | **32/32 berde**, aldaketarik gabe. Estaldura: `app/services` **%98**. | ~10 min (estimazioa) |

> Denbora-zutabea gutxi gorabeherakoa da (saioko elkarrizketan oinarritutako
> estimazioa, ez zen automatikoki neurtu). pytest-en exekuzio erreala: 1 s
> inguru exekuzio bakoitzeko.

## 2. Onarpen-checklista

- [x] Gutxienez 6 test, ertz-kasuak barne (`%`, `_`, zuriuneak, hutsa):
      8 funtzio / 9 kasu.
- [x] Test guztiak berde, baseline osoa barne: **32 passed**
      (baseline 23 — `test_tickets.py` 13 + `test_services.py` 10 — eta
      bilaketa 9). Oharra: gidaren checklistak "31 passed" dio, baina repo
      honetako baselinea 23 da; guztira 32.
- [x] Estaldura `app.services` > %80: **%98** (46 stmt, 1 miss).
- [x] Testak ez dira aldatu inplementazioan edo refactorrean. Sortu ziren
      bezala geratu dira; ereduko lehen testa hitzez hitz mantendu da.
- [x] Kodea hitzez hitz azaltzeko modukoa: `_search_condition` eta
      `list_tickets` ikus 3. atalean.
- [x] Commit-a eginda.
- [x] AA erregistroan jasota (dokumentu hau).

## 3. Erabaki teknikoak (kodea azaltzeko)

```python
def _search_condition(term: str) -> ColumnElement[bool]:
    """Tituluan edo deskribapenean `term` bilatzeko baldintza.

    `%` eta `_` komodinak literaltzat hartzen dira (`autoescape=True`).
    """
    return or_(
        models.Ticket.title.icontains(term, autoescape=True),
        models.Ticket.description.icontains(term, autoescape=True),
    )
```

- `icontains` → `lower(zutabea) LIKE lower(:param)`: maiuskula/minuskula
  bereizketa ASCII mailan.
- `autoescape=True` → SQLAlchemy-k `%` → `/%`, `_` → `/_` bihurtzen ditu eta
  `ESCAPE '/'` eransten du. Gure kodea ez da escapingaz arduratzen.
- `or_`: tituluan **edo** deskribapenean.
- `term = q.strip() if q is not None else ""` eta `if term:` → `q` ez badator,
  hutsik badator edo zuriune hutsa bada, ez da iragazkirik aplikatzen.
- `status`/`priority` iragazkiekin `AND` bidez konbinatzen da; emaitzak `id`
  ordenan datoz.

### `%` eta `_` nola tratatzen diren

`LIKE`-n `%` edozein luzerako katea da eta `_` karaktere bakarra. Bilaketa
naive batek (`LIKE '%' || q || '%'`) sasi-postiboak emango lituzke:

- `q="100%"` → `%100%%` → `"1000 ordainduta"` ere bat dator.
- `q="ticket_a"` → `%ticket_a%` → `"ticketXa"` ere bat dator.

Konponbidea komodinak ihes egitea eta `ESCAPE` adieraztea da (ez karaktereak
kentzea). `autoescape=True`-rekin sortzen den SQLa:

```sql
-- q = "100%"
lower(title) LIKE '%' || lower('100/%') || '%' ESCAPE '/'
-- q = "ticket_a"
lower(title) LIKE '%' || lower('ticket/_a') || '%' ESCAPE '/'
```

Eskuz egingo bagenu, escape-karakterea bera lehenengo ihes egitea derrigorrezkoa
litzateke (ordena: `\` → `\\`, gero `%` → `\%`, gero `_` → `\_`); `autoescape`-k
hori guztia eta escape-karakterearen aukera segurua bermatzen ditu.

## 4. Gogoeta

**Zein test harrapatu zuen akatsik ohikoena?**
`test_bilaketa_portzentua_literala_da` eta `test_bilaketa_azpimarra_literala_da`.
Inplementazio ohikoenak (q zuzenean `LIKE`/`contains`-era pasatzea, escaping-ik
gabe) gainerako 7 kasuak berde pasatzen ditu; bi hauek soilik jartzen dute
gorri. Hau da TDDaren balioa: akats klasikoa ez da "uste nuen ondo zegoela"
geratu, testak lehenago harrapatu zuen.

**Zergatik da garrantzitsua `%` eta `_` literal bihurtzea?**
Erabiltzailearentzat bilaketa `q` testu hutsa da, ez SQL patroia. Escaping-ik
gabe emaitzak okerrak dira (sasi-postiboak) eta erabiltzaileak nahi gabe (edo
nahita) bilaketa zabal dezake. Gainera, `q`-ren edukia ez da inoiz SQL
injekziorako bide (parametro lotuak dira); arazoa `LIKE`-ren semantikarena da,
ez segurtasunarena.

**Zer gertatzen da testak geroago idazten badira?**
Inplementazioa amaituta, testek oraingo jokabidea "zuri" bihurtzeko joera dute:
ertz-kasuak (wildcardak, zuriuneak, `q` hutsa) berandu edo inoiz ez dira
aurkitzen, eta akatsak produkziora iristen dira. Gainera, ezin da bereizi
"eskakizuna" eta "istripuzko jokabidea", eta refactor-a arriskutsuagoa da
sarebabesik gabe. Lehenago idatzita, kasu bakoitzak baldintza bat finkatzen du
eta gorritik berdera igarotzeak frogatzen du kodea baldintza hori betetzera
iritsi dela.

## 5. Komandoak

```bash
uv pip install --python .venv\Scripts\python.exe -e ".[dev]"
pytest tests/test_bilaketa.py -q
pytest -q
pytest --cov=app.services --cov-report=term-missing
ruff check .
```
