
from lxml import etree

try:
    # Učitavamo XML dokument
    dokument = etree.parse("faktura.xml")

    # Uzimamo glavni element: <faktura>
    faktura = dokument.getroot()

    # Čitamo podatke iz XML elemenata
    broj = faktura.findtext("broj")
    izdavalac = faktura.findtext("izdavalac")
    primalac = faktura.findtext("primalac")
    datum = faktura.findtext("datum")
    iznos = faktura.findtext("iznos")

    # Prikazujemo podatke
    print("Podaci pročitani iz XML dokumenta:")
    print("Broj:", broj)
    print("Izdavalac:", izdavalac)
    print("Primalac:", primalac)
    print("Datum:", datum)
    print("Iznos:", iznos)

except (OSError, etree.XMLSyntaxError) as greska:
    print("Greška pri čitanju XML dokumenta:", greska)
