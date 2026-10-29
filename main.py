
faktura1 = {
    "broj": "FA-2026-001",
    "izdavalac": "Firma Alfa d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-23",
    "iznos": 12000.00
}

faktura2 = {
    "broj": "FA-2026-002",
    "izdavalac": "Firma Gamma d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-23",
    "iznos": 8500.00
}

# Pravimo listu od prve dve fakture
fakture = [faktura1, faktura2]

# Definisemo trecu fakturu
faktura3 = {
    "broj": "FA-2026-003",
    "izdavalac": "Firma Delta d.o.o.",
    "primalac": "Firma Beta d.o.o.",
    "datum": "2026-10-23",
    "iznos": 15000.00
}

# Dodajemo trecu fakturu u listu
fakture.append(faktura3)

# Prikazujemo sve fakture
print("EVIDENCIJA FAKTURA")
print("------------------")

for faktura in fakture:
    print("Broj:", faktura["broj"])
    print("Izdavalac:", faktura["izdavalac"])
    print("Iznos:", faktura["iznos"], "RSD")
    print("------------------")

print("Ukupan broj faktura:", len(fakture))

print()
print("PRETRAGA FAKTURE")
print("----------------")

trazeni_broj = "FA-2026-002"
pronasao = False

for faktura in fakture:
    if faktura["broj"] == trazeni_broj:
        print("Faktura je pronadjena!")
        print("Broj:", faktura["broj"])
        print("Izdavalac:", faktura["izdavalac"])
        print("Primalac:", faktura["primalac"])
        print("Datum:", faktura["datum"])
        print("Iznos:", faktura["iznos"], "RSD")

        pronasao = True
        break

if not pronasao:
    print("Faktura nije pronadjena.")

print()
print("IZMENA FAKTURE")
print("--------------")

trazeni_broj = "FA-2026-002"
novi_iznos = 9000.00
pronasao = False

for faktura in fakture:
    if faktura["broj"] == trazeni_broj:
        print("Stari iznos:", faktura["iznos"], "RSD")

        faktura["iznos"] = novi_iznos

        print("Novi iznos:", faktura["iznos"], "RSD")
        pronasao = True
        break

if not pronasao:
    print("Faktura nije pronadjena.")

print()
print("BRISANJE FAKTURE")
print("----------------")

trazeni_broj = "FA-2026-003"
faktura_za_brisanje = None

for faktura in fakture:
    if faktura["broj"] == trazeni_broj:
        faktura_za_brisanje = faktura
        break

if faktura_za_brisanje is not None:
    fakture.remove(faktura_za_brisanje)
    print("Faktura", trazeni_broj, "je obrisana.")
else:
    print("Faktura nije pronadjena.")

print("Preostali broj faktura:", len(fakture))
