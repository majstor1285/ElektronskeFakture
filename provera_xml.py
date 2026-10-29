
from lxml import etree

try:
    # Učitavamo XSD šemu
    shema_dokument = etree.parse("faktura.xsd")
    shema = etree.XMLSchema(shema_dokument)

    # Učitavamo XML dokument
    xml_dokument = etree.parse("faktura.xml")

    # Proveravamo da li XML odgovara XSD šemi
    if shema.validate(xml_dokument):
        print("XML dokument je ispravan prema XSD šemi.")
    else:
        print("XML dokument nije ispravan.")
        print(shema.error_log)

except (
    OSError,
    etree.XMLSyntaxError,
    etree.XMLSchemaParseError
) as greska:
    print("Greška pri proveri:", greska)
