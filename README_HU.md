# CLOG — Cisco Logging and Observation Gadget

*Minden jog fenntartva — Byte Busters INC.*

---

## Verziók

A CLOG két kiadásban érhető el:

| | **CLOG Lite v1.0** | **CLOG v1.2.dev** |
|---|---|---|
| Célközönség | Gyors, egyszerű naplózás | Teljes körű eszközkezelés |
| Menürendszer | Lapos, egy szintű | Hierarchikus, több szintű |
| Kimeneti fájlok | Rögzített nevek, aktuális mappa | Időbélyeges, hosztnév szerinti mappába |
| Hosznév felismerés | ✗ | ✓ Automatikus, az eszközről |
| Routing almenü | ✗ | ✓ Statikus + dinamikus protokollok |
| Dinamikus routing (OSPF/RIP/EIGRP/IGRP) | ✗ | ✓ |
| ARP / MAC tábla | ✗ | ✓ |
| DHCP ütközések | ✗ | ✓ |
| Helyi konfig mentés | ✓ (rögzített fájlnév) | ✓ (időbélyeggel) |
| Távoli mentés (TFTP/FTP) | ✗ | ✓ |
| NVRAM mentés / törlés | ✗ | ✓ |
| Verzió / üzemidő info | ✓ | ✓ |
| Promptok nyelve | Magyar | Angol |

---

## Melyik verziót válasszam?

**Lite-ot válassz, ha:**
- Gyorsan, egyszerűen szeretnél egy-két dolgot naplózni
- Egyszeri ellenőrzést végzel egyetlen eszközön
- Minimális kimenetet szeretnél

**v1.2-t válassz, ha:**
- Több eszközt kezelsz, vagy rendszeres auditokat végzel
- Időbélyeges, rendezett naplóarchívumra van szükséged
- Távoli mentést, NVRAM-műveletet vagy dinamikus routing áttekintést szeretnél

---

## Követelmények

Mindkét verzióhoz szükséges:

- Python 3.7+
- [Netmiko](https://github.com/ktbyers/netmiko)

```bash
pip install netmiko
```

---

## CLOG Lite v1.0

### Áttekintés

Egy minimális, egyfájlos eszköz Cisco IOS eszközökhöz való gyors csatlakozáshoz és parancsok kimenetének mentéséhez. Az egyszerűségre tervezve — nincs almenü, nincs mappastruktúra, csak csatlakozás és naplózás.

### Használat

```bash
python clog-lite.py
```

A program bekéri az eszköz IP-címét, felhasználónevét, jelszavát és enable jelszavát. Az eszköz minden esetben privileged exec (enable) módba lép csatlakozáskor.

### Elérhető parancsok

| Választás | Parancs | Kimeneti fájl |
|---|---|---|
| 1 | `show ip int brief` | `interface_log.txt` |
| 2 | `show ip route` | `route_log.txt` |
| 3 | `show run` | `config_backup.txt` |
| 4 | `show ip dhcp binding` | `dhcp_bindings.txt` |
| 5 | `show version` | `version_info.txt` |
| 0 | — | Kilépés |

### Kimenet

A fájlok rögzített névvel az **aktuális munkakönyvtárba** kerülnek. Ha ugyanazt a parancsot kétszer futtatod, a korábbi fájl felülíródik.

### Megjegyzések

- A promptok **magyarul** jelennek meg
- Nincs időbélyeg és nincs almappa — ezt tartsd szem előtt, ha több eszközt naplózol egyszerre

---

## CLOG v1.2.dev

### Áttekintés

A teljes funkcionalitású kiadás. Cisco IOS vagy IOS-XE eszközhöz csatlakozik, automatikusan lekéri a hosztnevet, és minden naplót időbélyeggel ellátott fájlba ment, az eszköz saját mappájába. Kibővített menüt tartalmaz: routing protokollok, ARP/MAC táblák, DHCP ütközések, távoli mentés és NVRAM-műveletek.

### Használat

```bash
python CLOG_V1_2.py
```

### Bejelentkezési adatok

| Mező | Leírás |
|---|---|
| Eszköztípus | `cisco_ios` vagy `cisco_xe` |
| Hoszt | IP-cím vagy hosztnév |
| Felhasználónév | SSH felhasználónév |
| Jelszó | SSH jelszó (rejtett bevitel) |
| Enable jelszó | Enable jelszó, ha szükséges (rejtett, opcionális) |

### Menüstruktúra

```
Főmenü
├── 1 - DHCP információk
│   ├── 1 - DHCP hozzárendelések
│   └── 2 - DHCP ütközések
├── 2 - Interfészek
│   ├── 1 - Összefoglaló állapot
│   └── 2 - Részletes adatok
├── 3 - Útválasztás
│   ├── 1 - Teljes útválasztási tábla
│   ├── 2 - Statikus útvonalak (tábla)
│   ├── 3 - Statikus útvonalak (konfiguráció)
│   └── 4 - Dinamikus útválasztási protokollok
│       ├── 1 - OSPF szomszédok
│       ├── 2 - RIP adatbázis
│       ├── 3 - EIGRP szomszédok
│       └── 4 - IGRP információk
├── 4 - Táblák
│   ├── 1 - ARP tábla
│   └── 2 - MAC cím tábla
├── 5 - Eszközinformáció / Mentés / NVRAM
│   ├── 1 - Verzió / üzemidő
│   ├── 2 - Helyi mentés (szövegfájl)
│   ├── 3 - Távoli mentés (TFTP/FTP)
│   ├── 4 - Futó konfiguráció mentése NVRAM-ba
│   └── 5 - NVRAM törlése
└── 6 - Kilépés
```

### Kimenet

A naplók az eszköz hosztneve alapján elnevezett mappába kerülnek:

```
<hostnév>/
    interfaces_brief_2025-01-15_10-30-00.txt
    routing_table_2025-01-15_10-31-05.txt
    running-config_2025-01-15_10-32-10.txt
    ...
```

Minden fájl tartalmaz egy fejlécet az eszköz nevével, a paranccsal és az időbélyeggel.

### Figyelmeztetések

> **NVRAM törlése** — Ez a művelet véglegesen törli a startup-config fájlt. Az eszköz a következő újraindítás után konfiguráció nélkül indul el. A végrehajtás előtt megerősítési prompt jelenik meg.

> **Távoli mentés** — Elérhető TFTP vagy FTP szerver szükséges. A Cisco eszköz által generált interaktív promptokat a program automatikusan kezeli.

---

## Változásnapló

| Verzió | Megjegyzések |
|---|---|
| v1.2.dev | `getpass` hozzáadva; időbélyeges naplók; hosztnév szerinti mappák; távoli mentés; NVRAM-műveletek; dinamikus routing almenü; ARP/MAC táblák; DHCP ütközés napló |
| v1.1 | Kezdeti strukturált menürendszer |
| v1.0 Lite | Önálló egyszerűsített kiadás; lapos menü; magyar promptok |

---

## Licenc

Minden jog fenntartva — **Byte Busters INC.**
Jogosulatlan terjesztés vagy módosítás tilos.
