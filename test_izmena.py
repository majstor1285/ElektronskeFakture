
import requests

adresa_servisa = "http://127.0.0.1:8000"

broj_fakture = "FA-2026-003"

izmenjena_faktura = {
    "broj": broj_fakture,
    "izdavalac": "Firma Delta d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-23",
    "iznos": 18000.00
}

try:
    odgovor = requests.put(
        adresa_servisa + "/fakture/" + broj_fakture,
        json=izmenjena_faktura
    )

    odgovor.raise_for_status()

    print("Odgovor servisa:")
    print(odgovor.json())

    # Proveravamo da li je novi iznos sačuvan
    provera = requests.get(
        adresa_servisa + "/fakture/" + broj_fakture
    )

    provera.raise_for_status()

    print("\nFaktura nakon izmene:")
    print(provera.json())

except requests.exceptions.RequestException as greska:
    print("Greška u komunikaciji sa servisom:", greska)
