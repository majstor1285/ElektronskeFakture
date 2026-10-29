import requests

adresa_servisa = "http://127.0.0.1:8000"

# API kljuc za pristup servisu
zaglavlja = {
    "X-API-Key": "***UKLONJENO***"
}

# Podaci nove fakture
nova_faktura = {
    "broj": "FA-2026-005",
    "izdavalac": "Firma Zeta d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-27",
    "iznos": 19500.00
}

try:
    # Slanje nove fakture servisu
    odgovor = requests.post(
        adresa_servisa + "/fakture",
        json=nova_faktura,
        headers=zaglavlja
    )

    odgovor.raise_for_status()

    print("Odgovor servisa:")
    print(odgovor.json())

    # Ucitavanje faktura nakon slanja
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
