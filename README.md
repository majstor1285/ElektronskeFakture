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
- Frankfurter API – javni REST servis za preuzimanje deviznih kurseva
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
- preuzimanje aktuelnog deviznog kursa korišćenjem spoljnog Frankfurter REST API-ja.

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

## 5. Instalacija i pokretanje projekta

### 5.1. Preduslovi

Za pokretanje projekta potrebno je imati instaliran Python i odgovarajuće biblioteke.

Biblioteke se instaliraju iz komandne linije komandom:

```bash
pip install fastapi uvicorn requests lxml
```
### 5.2. Podešavanje API ključa

REST servis i klijentska aplikacija koriste API ključ za zaštitu pristupa. Ključ se ne čuva u izvornom kodu, već se učitava iz promenljive okruženja `API_KLJUC`.

U Windows PowerShell-u promenljiva se podešava komandom:

```powershell
$env:API_KLJUC = "OVDE_UNESI_SVOJ_TAJNI_KLJUC"
```

Istu promenljivu potrebno je podesiti u svakom PowerShell prozoru u kojem se pokreće servis ili klijentska aplikacija.

Stvarna vrednost API ključa ne upisuje se u izvornu dokumentaciju niti se objavljuje na GitHub-u.

### 5.3. Pokretanje REST servisa

U komandnoj liniji potrebno je otvoriti direktorijum projekta i pokrenuti servis komandom:

```bash
python -m uvicorn servis:app --reload
```

Nakon pokretanja, servis je dostupan na adresi:

`http://127.0.0.1:8000`

OpenAPI dokumentacija i Swagger UI dostupni su na adresi:

`http://127.0.0.1:8000/docs`

### 5.4. Pokretanje klijentske aplikacije

U drugom prozoru komandne linije, iz direktorijuma projekta, pokreće se klijentska aplikacija:

```bash
python klijent.py
```

Klijent šalje HTTP zahteve REST servisu i prikazuje rezultate komunikacije.

### 5.5. Integracija sa spoljnim servisom

REST servis omogućava komunikaciju sa javnim Frankfurter API servisom za preuzimanje deviznih kurseva.

Za preuzimanje kursa koristi se endpoint:

`GET /kurs/{osnovna_valuta}/{ciljna_valuta}`

Primer zahteva za preuzimanje kursa između evra (EUR) i američkog dolara (USD):

`http://127.0.0.1:8000/kurs/EUR/USD`

Servis šalje HTTP zahtev spoljnjem Frankfurter API servisu, preuzima odgovor u JSON formatu i vraća osnovnu valutu, ciljnu valutu, kurs i datum.

Za pristup endpoint-u potrebno je proslediti API ključ u HTTP zaglavlju `X-API-Key`.

Primer uspešnog odgovora:

```json
{
    "osnovna_valuta": "EUR",
    "ciljna_valuta": "USD",
    "kurs": 1.09,
    "datum": "2026-12-01"
}

## 6. Pokretanje pomoću Docker-a

Projekat se može pokrenuti i u Docker kontejneru.

Nakon instalacije i pokretanja Docker Desktop aplikacije, u direktorijumu projekta izvršava se komanda za izgradnju slike:

```bash
docker build -t elektronske-fakture .
```

Pokretanje kontejnera vrši se komandom:

```bash
docker run -d --name fakture-kontejner -p 8000:8000 -e API_KLJUC elektronske-fakture

Promenljiva okruženja `API_KLJUC` prosleđuje se Docker kontejneru iz okruženja u kojem se izvršava komanda. Pre pokretanja kontejnera potrebno je podesiti API ključ u PowerShell-u, prema uputstvu iz odeljka 5.2.

Nakon pokretanja, REST servis dostupan je na adresi:

`http://127.0.0.1:8000`

Swagger UI dokumentacija dostupna je na adresi:

`http://127.0.0.1:8000/docs`

Zaustavljanje kontejnera vrši se komandom:

```bash
docker stop fakture-kontejner
```

