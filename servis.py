from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from lxml import etree
from baza import povezi_bazu, napravi_tabelu, dodaj_pocetne_fakture
from fastapi.security import APIKeyHeader
import requests
import os

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)

API_KLJUC = os.getenv("API_KLJUC")


def proveri_api_kljuc(
    api_kljuc: str = Depends(api_key_header)
):
    if not API_KLJUC or api_kljuc != API_KLJUC:
        raise HTTPException(
            status_code=401,
            detail="Neispravan ili nedostajuci API kljuc"
        )


app = FastAPI(
    title="Elektronske fakture",
    dependencies=[Depends(proveri_api_kljuc)]
)


class Faktura(BaseModel):
    broj: str
    izdavalac: str
    primalac: str
    datum: str
    iznos: float


class Poruka(BaseModel):
    poruka: str


class OdgovorKursa(BaseModel):
    osnovna_valuta: str
    ciljna_valuta: str
    kurs: float
    datum: str

class OdgovorIzmene(BaseModel):
    poruka: str
    faktura: Faktura


class OdgovorBrisanja(BaseModel):
    poruka: str
    broj: str


class OdgovorXML(BaseModel):
    poruka: str
    faktura: Faktura


# Priprema baze pri pokretanju servisa
napravi_tabelu()
dodaj_pocetne_fakture()

@app.get("/", response_model=Poruka)
def pocetna():
    return {"poruka": "REST servis za elektronske fakture radi!"}


@app.get("/kurs/{osnovna_valuta}/{ciljna_valuta}", response_model=OdgovorKursa)
def preuzmi_kurs(osnovna_valuta: str, ciljna_valuta: str):

    osnovna = osnovna_valuta.upper()
    ciljna = ciljna_valuta.upper()

    url = (
        f"https://api.frankfurter.dev/v1/latest"
        f"?base={osnovna}&symbols={ciljna}"
    )

    try:
        odgovor = requests.get(url, timeout=10)

        if odgovor.status_code == 404:
            raise HTTPException(
                status_code=400,
                detail="Nepoznata valuta ili neispravan zahtev"
            )

        odgovor.raise_for_status()
        podaci = odgovor.json()

        if ciljna not in podaci.get("rates", {}):
            raise HTTPException(
                status_code=400,
                detail="Trazeni kurs nije dostupan"
            )

        return {
            "osnovna_valuta": osnovna,
            "ciljna_valuta": ciljna,
            "kurs": podaci["rates"][ciljna],
            "datum": podaci["date"]
        }

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Isteklo je vreme cekanja na odgovor spoljnog servisa"
        )

    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Greska pri komunikaciji sa spoljnim servisom za devizne kurseve"
        )

    except (KeyError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Neispravan odgovor spoljnog servisa"
        )




@app.get("/fakture", response_model=list[Faktura])
def prikazi_fakture():
    veza = povezi_bazu()
    redovi = veza.execute(
        "SELECT * FROM fakture ORDER BY broj"
    ).fetchall()
    rezultat = [dict(red) for red in redovi]
    veza.close()
    return rezultat


@app.get(
    "/fakture/{broj_fakture}",
    response_model=Faktura,
    responses={
        401: {"description": "Neispravan ili nedostajući API ključ"},
        404: {"description": "Faktura nije pronađena"},
        500: {"description": "Interna greška servera"}
    }
)
def prikazi_jednu_fakturu(broj_fakture: str):
    veza = povezi_bazu()
    red = veza.execute(
        "SELECT * FROM fakture WHERE broj = ?",
        (broj_fakture,)
    ).fetchone()
    veza.close()

    if red is None:
        return JSONResponse(
    status_code=404,
    content={"poruka": "Faktura nije pronađena"}
)

    return dict(red)


@app.post(
    "/fakture",
    response_model=Poruka,
    status_code=201,
    responses={
        401: {"description": "Neispravan ili nedostajući API ključ"},
        409: {"description": "Faktura sa ovim brojem već postoji"},
        422: {"description": "Neispravni ili nedostajući podaci u zahtevu"},
        500: {"description": "Interna greška servera"}
    }
)
def dodaj_fakturu(nova_faktura: Faktura):
    veza = povezi_bazu()

    postojeca = veza.execute(
        "SELECT broj FROM fakture WHERE broj = ?",
        (nova_faktura.broj,)
    ).fetchone()

    if postojeca is not None:
        veza.close()
        return JSONResponse(
            status_code=409,
            content={"poruka": "Faktura sa ovim brojem već postoji"}
        )

    veza.execute("""
        INSERT INTO fakture (broj, izdavalac, primalac, datum, iznos)
        VALUES (?, ?, ?, ?, ?)
    """, (
        nova_faktura.broj,
        nova_faktura.izdavalac,
        nova_faktura.primalac,
        nova_faktura.datum,
        nova_faktura.iznos
    ))

    veza.commit()
    veza.close()

    return {"poruka": "Faktura je uspešno dodata"}


@app.put(
    "/fakture/{broj_fakture}",
    response_model=OdgovorIzmene,
    responses={
        401: {"description": "Neispravan ili nedostajući API ključ"},
        404: {"description": "Faktura nije pronađena"},
        422: {"description": "Neispravni ili nedostajući podaci u zahtevu"},
        500: {"description": "Interna greška servera"}
    }
)
def izmeni_fakturu(broj_fakture: str, izmenjena_faktura: Faktura):
    veza = povezi_bazu()

    rezultat = veza.execute("""
        UPDATE fakture
        SET izdavalac = ?, primalac = ?, datum = ?, iznos = ?
        WHERE broj = ?
    """, (
        izmenjena_faktura.izdavalac,
        izmenjena_faktura.primalac,
        izmenjena_faktura.datum,
        izmenjena_faktura.iznos,
        broj_fakture
    ))

    veza.commit()

    if rezultat.rowcount == 0:
        veza.close()
        return JSONResponse(
    status_code=404,
    content={"poruka": "Faktura nije pronađena"}
)

    red = veza.execute(
        "SELECT * FROM fakture WHERE broj = ?",
        (broj_fakture,)
    ).fetchone()

    veza.close()

    return {
        "poruka": "Faktura je uspešno izmenjena",
        "faktura": dict(red)
    }

@app.delete(
    "/fakture/{broj_fakture}",
    response_model=OdgovorBrisanja,
    responses={
        401: {"description": "Neispravan ili nedostajući API ključ"},
        404: {"description": "Faktura nije pronađena"},
        500: {"description": "Interna greška servera"}
    }
)
def obrisi_fakturu(broj_fakture: str):
    veza = povezi_bazu()

    rezultat = veza.execute(
        "DELETE FROM fakture WHERE broj = ?",
        (broj_fakture,)
    )

    veza.commit()

    if rezultat.rowcount == 0:
        veza.close()
        return JSONResponse(
            status_code=404,
            content={"poruka": "Faktura nije pronađena"}
        )

    veza.close()

    return {
        "poruka": "Faktura je uspešno obrisana",
        "broj": broj_fakture
    }


@app.post(
    "/fakture/xml",
    response_model=OdgovorXML,
    responses={
        200: {"description": "XML faktura je uspešno primljena i sačuvana"},
        400: {"description": "XML dokument nije ispravan ili ne odgovara XSD šemi"},
        401: {"description": "Neispravan ili nedostajući API ključ"},
        409: {"description": "Faktura sa ovim brojem već postoji"},
        500: {"description": "Interna greška servera"}
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/xml": {
                    "schema": {
                        "type": "string"
                    }
                }
            }
        }
    }
)
async def primi_xml_fakturu(zahtev: Request):
    # Učitavamo XML koji je klijent poslao
    sadrzaj = await zahtev.body()

    try:
        # Učitavamo XSD šemu
        xsd_dokument = etree.parse("faktura.xsd")
        xsd_shema = etree.XMLSchema(xsd_dokument)

        # Parsiramo XML i proveravamo ga prema XSD šemi
        xml_dokument = etree.fromstring(sadrzaj)
        xsd_shema.assertValid(xml_dokument)

        # Izdvajamo podatke iz XML-a
        faktura = {
            "broj": xml_dokument.findtext("broj"),
            "izdavalac": xml_dokument.findtext("izdavalac"),
            "primalac": xml_dokument.findtext("primalac"),
            "datum": xml_dokument.findtext("datum"),
            "iznos": float(xml_dokument.findtext("iznos"))
        }

    except (etree.XMLSyntaxError, etree.DocumentInvalid,
            etree.XMLSchemaParseError, ValueError, TypeError) as greska:
        return JSONResponse(
            status_code=400,
            content={"poruka": "XML dokument nije ispravan", "detalji": str(greska)}
        )

    veza = povezi_bazu()

    postojeca = veza.execute(
        "SELECT broj FROM fakture WHERE broj = ?",
        (faktura["broj"],)
    ).fetchone()

    if postojeca is not None:
        veza.close()
        return JSONResponse(
            status_code=409,
            content={"poruka": "Faktura sa ovim brojem već postoji"}
        )

    veza.execute("""
        INSERT INTO fakture (broj, izdavalac, primalac, datum, iznos)
        VALUES (?, ?, ?, ?, ?)
    """, (
        faktura["broj"],
        faktura["izdavalac"],
        faktura["primalac"],
        faktura["datum"],
        faktura["iznos"]
    ))

    veza.commit()
    veza.close()

    return {
        "poruka": "XML faktura je uspešno primljena i sačuvana",
        "faktura": faktura
    }
