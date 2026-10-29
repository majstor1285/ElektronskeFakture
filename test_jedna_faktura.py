
import requests

adresa_servisa = "http://127.0.0.1:8000"
broj_fakture = "FA-2026-003"

try:
    odgovor = requests.get(
        adresa_servisa + "/fakture/" + broj_fakture
    )

    odgovor.raise_for_status()

    faktura = odgovor.json()

    print("Podaci o traženoj fakturi:")
    print("Broj:", faktura["broj"])
    print("Izdavalac:", faktura["izdavalac"])
    print("Primalac:", faktura["primalac"])
    print("Datum:", faktura["datum"])
    print("Iznos:", faktura["iznos"])

except requests.exceptions.RequestException as greska:
    print("Greška u komunikaciji sa servisom:", greska)
