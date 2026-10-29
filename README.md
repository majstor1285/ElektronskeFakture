# Elektronske fakture

## 1. Opis projekta

Projekat „Elektronske fakture” predstavlja jednostavan distribuirani sistem za prijem, evidenciju i izmenu elektronskih faktura. Sistem se sastoji od dve aplikacije koje komuniciraju preko računarske mreže.

**Sistem A – servis:** prima zahteve, proverava podatke faktura i čuva ih u SQLite bazi podataka.

**Sistem B – klijent:** šalje zahteve servisu i prikazuje rezultate komunikacije.

## 2. Korišćene tehnologije

- Python
- FastAPI – implementacija REST veb servisa
- Uvicorn – pokretanje servisa
- SQLite – čuvanje podataka
- XML – format za razmenu faktura
- XSD – definisanje i provera strukture XML dokumenta
- lxml – obrada i validacija XML dokumenata
- Requests – HTTP komunikacija klijenta sa servisom
- OpenAPI / Swagger UI – dokumentovanje i testiranje API-ja
- Git i GitHub – upravljanje izvornim kodom

## 3. Funkcionalnosti sistema

Servis omogućava:

- dodavanje nove fakture;
- prikaz svih evidentiranih faktura;
- prikaz pojedinačne fakture;
- izmenu postojeće fakture;
- brisanje fakture;
- prijem fakture u XML formatu;
- proveru XML dokumenta prema XSD šemi;
- zaštitu pristupa pomoću API ključa;
- vraćanje odgovarajućih HTTP statusnih kodova za pojedine greške.

## 4. Struktura projekta

Najvažniji fajlovi projekta:

- `servis.py` – implementacija REST servisa;
- `klijent.py` – klijentska aplikacija;
- `baza.py` – priprema i povezivanje sa SQLite bazom;
- `fakture.db` – SQLite baza podataka, kreira se ili koristi lokalno;
- `faktura.xml` – primer XML fakture;
- `faktura.xsd` – XML šema za proveru strukture fakture;
- `faktura_nova.xml` – primer dodatne XML fakture;
- `provera_xml.py` – provera XML dokumenta prema XSD šemi;
- `citaj_xml.py` – primer čitanja XML dokumenta;
- `posalji_xml_fakturu.py` i `posalji_pravi_xml.py`