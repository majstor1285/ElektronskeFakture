
import requests

adresa_servisa = "http://127.0.0.1:8000/fakture/xml"

try:
    # Čitamo originalni XML dokument
    with open("faktura_nova.xml", "rb") as fajl:
        xml_sadrzaj = fajl.read()

    # Šaljemo originalni XML direktno servisu
    odgovor = requests.post(
        adresa_servisa,
        data=xml_sadrzaj,
        headers={"Content-Type": "application/xml"}
    )

    print("HTTP status:", odgovor.status_code)
    print("Odgovor servisa:")
    print(odgovor.json())

except requests.exceptions.RequestException as greska:
    print("Greška u komunikaciji sa servisom:", greska)

except OSError as greska:
    print("Greška pri čitanju XML fajla:", greska)
