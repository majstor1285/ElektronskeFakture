
import requests
from lxml import etree

adresa_servisa = "http://127.0.0.1:8000"

try:
    # Učitavamo fakturu iz XML dokumenta
    dokument = etree.parse("faktura.xml")
    faktura_xml = dokument.getroot()

    # Pretvaramo podatke iz XML-a u Python rečnik
    faktura = {
        "broj": faktura_xml.findtext("broj"),
        "izdavalac": faktura_xml.findtext("izdavalac"),
        "primalac": faktura_xml.findtext("primalac"),
        "datum": faktura_xml.findtext("datum"),
        "iznos": float(faktura_xml.findtext("iznos"))
    }

    print("Faktura pročitana iz XML-a:")
    print(faktura)

    # Šaljemo podatke REST servisu u JSON formatu
    odgovor = requests.post(
        adresa_servisa + "/fakture",
        json=faktura
    )

    odgovor.raise_for_status()

    print("\nOdgovor servisa:")
    print(odgovor.json())

except (OSError, etree.XMLSyntaxError) as greska:
    print("Greška pri čitanju XML-a:", greska)

except requests.exceptions.RequestException as greska:
    print("Greška u komunikaciji sa servisom:", greska)

except (TypeError, ValueError) as greska:
    print("Greška u podacima fakture:", greska)
