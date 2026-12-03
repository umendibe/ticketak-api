# E4 — AAk sortutako PR baten review-a

**Saioa:** 4 · **Iraupena:** 45 min · **Modua:** bikoteka  
**Entregagarria:** review checklista + iruzkinak + konponketa commit bat

**Izena:** ______________________________  **Taldea:** ______________  **Data:** __________

---

## Helburua

AAk sortutako kodea **kritikoki** berrikustea. Kodea funtzionatzeak ez du esan nahi segurua, argia edo ondo probatua denik.

## Testuingurua

Irakasleak `pr-ai` branch bat emango dizu. Branch horretan AAk sortutako PR bat dago, baina **6 arazo** ditu. Zure lana da review-a egitea, iruzkinak idaztea eta konponketa bat aplikatzea.

> **Ez instalatu PR honetako dependendentziarik.** Lehenengo review-a egin; gero erabaki. PR batek menpekotasun arriskutsua ekar dezake.

## 1. urratsa — Brancha eta diff-a

```bash
git fetch
git switch pr-ai
git diff main...pr-ai
```

Irakurri diff-a osorik. Ez exekutatu kodea itsu; ulertu zer aldatzen duen.

## 2. urratsa — Review checklista

Markatu:

- [x] Arazoa konpontzen du? Beste ezer apurtzen du?
- [x] Probak daude? Berde daude?
- [x] Sekreturik edo datu sentikorrik?
- [ ] Sarrera balidatzen da?
- [x] SQL injection / XSS / baimen-arazoak? 
- [x] Erroreak ondo kudeatuta? 
- [ ] Kodea irakurgarria da? Izenak argiak? 
- [ ] Diff-a txikia eta erlazionatua? 
- [ ] Dokumentazioa eguneratuta dago? 
- [ ] Dependendentzia berriak justifikatuta?

## 3. urratsa — Iruzkinak idatzi

Bilatu gutxienez **6 arazo**. Kategoria hauek lagungarriak dira:

1. SQL injection edo kontsulta arriskutsua.
2. Sekretu hard-coded.
3. `except:` hutsa edo erroreak ezkutatzea.
4. Sarrera balidaziorik eza.
5. Test bat assertion gabe.
6. Dependendentzia zaharkitua edo arriskutsua.

Erabili txantiloi hau:

```text
Fitxategia: app/services.py
Lerroa: 58
Arazoa: Erabiltzailearen `term` balioa f-string bidez txertatzen da SQL kontsultan; SQL injection ahalbidetzen du.
Larritasuna: altua
Konponbidea: Erabili SQLAlchemy-ren parametro lotuak (`:term`) eta pasatu balioa parametrizatutako kontsulta gisa.
```

```text
Fitxategia: app/main.py
Lerroa: 19
Arazoa: API gako itxurako balio bat hard-coded dago.
Larritasuna: ertaina
Konponbidea: Beste fitxategi batean jarri.
```

```text
Fitxategia: app/services.py
Lerroa: 92
Arazoa: Bare `except`-ek edozein errore harrapatzen du. Ezabaketa huts eginda ere errorea ezkutatu eta arrakasta itxura eman dezake.
Larritasuna: altua
Konponbidea: Harrapatu dagokion salbuespen zehatza, rollback egin eta errorea berriro jaurti edo estandarizatutako errore-erantzun bihurtu.
```

```text
Fitxategia: app/schemas.py
Lerroa: 38
Arazoa: `TicketUpdate.title` eremuak gutxieneko luzera galdu du; PATCH bidez izenburu hutsa edo 1–2 karakterekoa gorde daiteke.
Larritasuna: ertaina
Konponbidea: Berrezarri gutxieneko luzera eta ziurtatu hutsuneak kendu ondoren ere balioa baliozkoa dela.
```

```text
Fitxategia: tests/test_tickets.py
Lerroa: 119
Arazoa: Proba berriak DELETE eskaera egiten du baina ez du erantzuna edo ezabaketaren emaitza egiaztatzen.
Larritasuna: baxua
Konponbidea: Egiaztatu erantzun-kodea 204 dela eta ticket-a ondoren 404 dela.
```

```text
Fitxategia: pyproject.toml
Lerroa: 16
Arazoa: `requests==2.19.1` dependientzia zaharra gehitu da, eta ez dirudi aplikazioak erabiltzen duenik.
Larritasuna: ertaina
Konponbidea: Kendu erabiltzen ez bada; beharrezkoa bada, erabili bertsio mantendu eta seguru bat, eta azaldu zergatik gehitzen den.
```

```text
Fitxategia: app/main.py
Lerroa: 49
Arazoa: Bilaketako `q` parametroak ez du luzera-balidaziorik; sarrera oso handiek alferrikako lana eragin dezakete.
Larritasuna: baxua
Konponbidea: Ezarri `q`-ri gutxieneko eta gehieneko luzera egokia, eta baztertu hutsik edo gehiegizko luzera duten balioak.
```

## 4. urratsa — AAri review-a eskatu

> Egin review hau: bilatu segurtasun-arazoak, erroreen kudeaketa, proba falta eta balidazioak. Eman iruzkinak larritasunaren arabera. Ez aldatu kodea.

Konparatu AAren review-a zurearekin:

| Arazoa | Nik aurkitu dut? | AAk aurkitu du? | Ados? |
|---|---|---|---|
| SQL injection bilaketa-kontsultan | Bai | Bai | Bai |
| Hard-coded API gako itxurako balioa | Bai | Bai | Bai |
| Ezabaketan bare `except` eta erroreak ezkutatzea | Bai | Bai | Bai |
| Sarrera-balidazioa: tituluaren gutxieneko luzera eta `q`-ren muga | Bai | Bai | Bai |
| Assertion-ik gabeko proba | Bai | Bai | Bai |
| Zaharkitua eta erabili gabea dirudien `requests` dependientzia | Bai | Bai | Bai |

## 5. urratsa — Konponketa bat

**Aukeratutako arazoa:** SQL injection bilaketa-kontsultan (`app/services.py`, 58. lerroa).

**Konponketa:** Kontsultak `:pattern` parametro lotua erabiltzen du, eta bilaketa-balioa bereizita pasatzen da.

## Onarpen-checklista

- [x] Gutxienez 5/6 arazo aurkitu.
- [x] Iruzkinak kokapena, arazoa, larritasuna eta konponbidea dute.
- [x] AAren review-a konparatu da.
- [x] Konponketa bat commit-ean.
- [x] Ez da testik aldatu justifikaziorik gabe.
- [x] AA erregistroan jasota.

## Gogoeta

> Zergatik da arriskutsuagoa AAk sortutako kodea berrikusi gabe onartzea? Zer begiratuko duzu lehenengo?

