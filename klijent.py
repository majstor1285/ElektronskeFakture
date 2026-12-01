
import requests
import os

adresa_servisa = "http://127.0.0.1:8000"

API_KLJUC = os.getenv("API_KLJUC")

zaglavlja = {"X-API-Key": API_KLJUC}

nova_faktura = {
    "broj": "FA-2026-005",
    "izdavalac": "Firma Zeta d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-27",
    "iznos": 19500.00
}

try:
    # Pokusavamo da dodamo fakturu
    odgovor = requests.post(
        adresa_servisa + "/fakture",
        json=nova_faktura,
        headers=zaglavlja
    )

    if odgovor.status_code == 409:
        print("Faktura vec postoji:", odgovor.json()["poruka"])
    else:
        odgovor.raise_for_status()
        print("Odgovor servisa:")
        print(odgovor.json())

    # Prikazujemo sve fakture, cak i ako je dodavanje odbijeno
    odgovor = requests.get(
        adresa_servisa + "/fakture",
        headers=zaglavlja
    )
    odgovor.raise_for_status()

    fakture = odgovor.json()

    print("\nFakture evidentirane u sistemu:")
    for faktura in fakture:
        print(
            faktura["broj"],
            "-",
            faktura["izdavalac"],
            "-",
            faktura["iznos"]
        )

except requests.exceptions.RequestException as greska:
    print("Greska u komunikaciji sa servisom:", greska)
