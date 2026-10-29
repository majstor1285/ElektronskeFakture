from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from lxml import etree
from baza import povezi_bazu, napravi_tabelu, dodaj_pocetne_fakture
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)

API_KLJUC = "***UKLONJENO***"


def proveri_api_kljuc(
    api_kljuc: str = Depends(api_key_header)
):
    if api_kljuc != API_KLJUC:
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


# Priprema baze pri pokretanju servisa
napravi_tabelu()
dodaj_pocetne_fakture()


@app.get("/")
def pocetna():
    return {"poruka": "REST servis za elektronske fakture radi!"}


@app.get("/fakture")
def prikazi_fakture():
    veza = povezi_bazu()
    redovi = veza.execute(
        "SELECT * FROM fakture ORDER BY broj"
    ).fetchall()
    rezultat = [dict(red) for red in redovi]
    veza.close()
    return rezultat


@app.get("/fakture/{broj_fakture}")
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


@app.post("/fakture")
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


@app.put("/fakture/{broj_fakture}")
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

@app.delete("/fakture/{broj_fakture}")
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
