---
name: api-endpoint
description: Sortu produkziorako prest dauden FastAPI endpoint-ak Pydantic v2 eskemekin, dependentzien injekzioarekin, patroi asinkronoekin eta errore-kudeaketa egituratuarekin. Erabili erabiltzaileak FastAPI ibilbideak (routes), API endpoint-ak, CRUD bideratzaileak (routers) edo Pydantic v2 eskaera/erantzun ereduak sortu, egituratu, berregituratu edo diseinatzeko eskatzen duenean.
---

# FastAPI + Pydantic v2 Endpoint-ak

Sortu produkziorako prest dauden FastAPI endpoint garbi eta idiomatikoak, Pydantic v2 eredu zorrotzekin, HTTP egoera-kode esplizituekin eta dependentzien injekzio egokiarekin.

## Noiz erabili

- FastAPI-n REST API endpoint, bideratzaile (router) edo CRUD baliabide berriak sortzean
- Eskaera/erantzun eskemak Pydantic v2-ra idaztean edo migratzean
- Lehendik dauden FastAPI ibilbideak tipatze, balidazio edo errore-kudeaketa hobea izateko berregituratzean
- Orrialdekatutako zerrenda-endpoint-ak, iragazkiak edo autentifikatutako ibilbideak diseinatzean

## Arkitektura eta lan-fluxua

Jarraitu erantzukizunen banaketa geruzatuari endpoint-ak sortzean:

1. **Eskemak (`schemas/<baliabidea>.py`)**: Definitu Pydantic v2 ereduak ORM edo datu-baseko ereduetatik bereizita.
2. **Bideratzailea (`routers/<baliabidea>.py`)**: Definitu `APIRouter` dagokion `prefix`, `tags`, `response_model` esplizitua eta `status_code` balioekin.
3. **Dependentziak (`dependencies.py`)**: Injektatu datu-baseko saioak, orrialdekatze-parametroak eta autentifikazioa/uneko erabiltzailea `Annotated[..., Depends(...)]` bidez.
4. **Zerbitzu / Biltegi geruza (Service / Repository)**: Atera negozio-logika eta datu-baseko kontsultak ibilbide-kudeatzaileetatik (route handlers), konplexutasuna bilaketa sinple batetik haratago doanean.

## Pydantic v2 konbentzioak

Erabili soilik Pydantic v2 sintaxi modernoa (inoiz ez v1 patroiak):

- **Konfigurazioa**: Erabili `model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)` `class Config:` erabili beharrean.
- **Eremuen balidazioa**: Erabili `Field(...)` murrizketetarako (`min_length`, `max_length`, `gt`, `le`, `pattern`, `examples`) eta `Annotated` motak berrerabilgarriak diren mota murriztuetarako.
- **Balidatzaile pertsonalizatuak**: Erabili `@field_validator("eremu_izena")` (`@classmethod`-ekin) eta `@model_validator(mode="after")`, `@validator` edo `@root_validator` erabili beharrean.
- **Serializazioa**: Erabili `.model_dump(exclude_unset=True)` eguneratze partzialetarako (`PATCH`) eta `.model_validate(obj)`, `.dict()` edo `.from_orm()` erabili beharrean.
- **Eskemen hierarkia**: Banatu ereduak argi eta garbi eragiketaren arabera:
  - `<Baliabidea>Base`: Eremu partekatuak
  - `<Baliabidea>Create`: `POST` eskaeran beharrezkoak diren eremuak
  - `<Baliabidea>Update`: Eremu guztiak `Optional[...] = None` (edo `T | None = None`) `PATCH` eskaeretarako
  - `<Baliabidea>Response`: Irteera-eskema `id`, denbora-zigiluekin eta `ConfigDict(from_attributes=True)` ezarpenarekin

## FastAPI endpoint estandarrak

- **Tipatze modernoa**: Erabili `Annotated` `Depends`, `Query`, `Path`, `Body` eta `Header` kasuetarako (adib., `db: Annotated[AsyncSession, Depends(get_db)]`).
- **Asinkronoa vs Sinkronoa**: Erabili `async def` blokeatzen ez duen S/I-rako (`AsyncSession`, `httpx`). Erabili `def` arrunta liburutegi sinkronoak edo blokeatzaileak deitzen badira, FastAPI-k hari-multzo (threadpool) batean exekuta ditzan gertaeren begizta (event loop) blokeatu gabe.
- **Egoera-kodeak**:
  - `201 Created`: baliabide bat sortzen duen `POST` eskaerarako
  - `200 OK`: `GET`, `PUT`, `PATCH` eskaeretarako
  - `204 No Content`: `DELETE` eskaerarako (itzuli `None`, erantzun-gorputzik gabe)
- **Errore-kudeaketa**: Jaurti `HTTPException` egoera-kode zehatzekin (`404`, `409`, `422`, `403`) eta `detail` mezu argiekin, edo definitu domeinuko salbuespen pertsonalizatuak `@app.exception_handler` bidez mapeatuta.
- **OpenAPI dokumentazioa**: Gehitu `summary`, `description` laburrak eta `responses={404: {"description": "..."}}` ibilbideetan.

## Erreferentziazko txantiloia

```python
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field

# --- Eskemak ---

class ItemBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120, examples=["Haririk gabeko teklatua"])
    price: float = Field(gt=0, examples=[79.99])
    is_active: bool = True


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    price: float | None = Field(default=None, gt=0)
    is_active: bool | None = None


class ItemResponse(ItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


# --- Bideratzailea (Router) ---

router = APIRouter(prefix="/items", tags=["items"])


@router.post(
    "/",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Sortu elementu berri bat",
)
async def create_item(
    payload: ItemCreate,
    service: Annotated[ItemService, Depends(get_item_service)],
) -> ItemResponse:
    return await service.create(payload)


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    responses={404: {"description": "Elementua ez da aurkitu"}},
    summary="Lortu elementua ID bidez",
)
async def get_item(
    item_id: UUID,
    service: Annotated[ItemService, Depends(get_item_service)],
) -> ItemResponse:
    item = await service.get(item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{item_id} elementua ez da aurkitu",
        )
    return item


@router.patch(
    "/{item_id}",
    response_model=ItemResponse,
    responses={404: {"description": "Elementua ez da aurkitu"}},
    summary="Eguneratu elementu bat partzialki",
)
async def update_item(
    item_id: UUID,
    payload: ItemUpdate,
    service: Annotated[ItemService, Depends(get_item_service)],
) -> ItemResponse:
    update_data = payload.model_dump(exclude_unset=True)
    updated = await service.update(item_id, update_data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{item_id} elementua ez da aurkitu",
        )
    return updated


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Elementua ez da aurkitu"}},
    summary="Ezabatu elementu bat",
)
async def delete_item(
    item_id: UUID,
    service: Annotated[ItemService, Depends(get_item_service)],
) -> None:
    deleted = await service.delete(item_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{item_id} elementua ez da aurkitu",
        )