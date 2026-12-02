
import sqlite3


def povezi_bazu():
    veza = sqlite3.connect("fakture.db")
    veza.row_factory = sqlite3.Row
    return veza


def napravi_tabelu():
    veza = povezi_bazu()

    veza.execute("""
        CREATE TABLE IF NOT EXISTS fakture (
            broj TEXT PRIMARY KEY,
            izdavalac TEXT NOT NULL,
            primalac TEXT NOT NULL,
            datum TEXT NOT NULL,
            iznos REAL NOT NULL
        )
    """)

    veza.commit()
    veza.close()


def dodaj_pocetne_fakture():
    veza = povezi_bazu()

    pocetne_fakture = [
    ("FA-2026-001", "Firma Alfa d.o.o.", "Firma Beta d.o.o.", "2026-10-23", 12500.00),
    ("FA-2026-002", "Firma Gamma d.o.o.", "Firma Beta d.o.o.", "2026-10-23", 8500.00),
    ("FA-2026-003", "Firma Delta d.o.o.", "Firma Beta d.o.o.", "2026-10-23", 18000.00),
    ("FA-2026-004", "Firma Epsilon d.o.o.", "Firma Beta d.o.o.", "2026-10-23", 22000.00),
    ("FA-2026-005", "Firma Zeta d.o.o.", "Firma Beta d.o.o.", "2026-10-27", 19500.00),
    ("FA-2026-006", "Firma Eta d.o.o.", "Firma Beta d.o.o.", "2026-10-29", 14500.00),
]

    veza.executemany("""
        INSERT OR IGNORE INTO fakture
        (broj, izdavalac, primalac, datum, iznos)
        VALUES (?, ?, ?, ?, ?)
    """, pocetne_fakture)

    veza.commit()
    veza.close()


if __name__ == "__main__":
    napravi_tabelu()
    dodaj_pocetne_fakture()
    print("Baza je spremna i početne fakture su proverene.")
