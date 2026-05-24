# CLOG — Cisco Logging and Observation Gadget

*All rights reserved — Byte Busters INC.*

---

## Versions

CLOG comes in two editions:

| | **CLOG Lite v1.0** | **CLOG v1.2.dev** |
|---|---|---|
| Target use | Quick, simple logging | Full-featured management |
| Menu system | Flat, single-level | Hierarchical, multi-level |
| Output files | Fixed filenames, current directory | Timestamped, organized by hostname folder |
| Hostname detection | ✗ | ✓ Auto-detected from device |
| Routing submenu | ✗ | ✓ Static + dynamic protocols |
| Dynamic routing (OSPF/RIP/EIGRP/IGRP) | ✗ | ✓ |
| ARP / MAC table | ✗ | ✓ |
| DHCP conflicts | ✗ | ✓ |
| Local config backup | ✓ (fixed filename) | ✓ (timestamped) |
| Remote backup (TFTP/FTP) | ✗ | ✓ |
| NVRAM save / erase | ✗ | ✓ |
| Version / uptime info | ✓ | ✓ |
| Language of prompts | Hungarian | English |

---

## Which version should I use?

**Use Lite if you:**
- Need a fast, no-frills log of one or two things
- Are running one-off checks on a single device
- Want minimal output clutter

**Use v1.2 if you:**
- Are managing multiple devices or doing regular audits
- Need timestamped, organized archives of logs
- Want remote backup, NVRAM operations, or dynamic routing visibility

---

## Requirements

Both versions require:

- Python 3.7+
- [Netmiko](https://github.com/ktbyers/netmiko)

```bash
pip install netmiko
```

---

## CLOG Lite v1.0

### Overview

A minimal single-file tool for quickly connecting to a Cisco IOS device and saving command output. Designed for simplicity — no submenus, no folder management, just connect and log.

### Usage

```bash
python clog-lite.py
```

You will be prompted for the device IP, username, password, and enable secret. The tool always enters enable (privileged exec) mode on connect.

### Available Commands

| Option | Command | Output file |
|---|---|---|
| 1 | `show ip int brief` | `interface_log.txt` |
| 2 | `show ip route` | `route_log.txt` |
| 3 | `show run` | `config_backup.txt` |
| 4 | `show ip dhcp binding` | `dhcp_bindings.txt` |
| 5 | `show version` | `version_info.txt` |
| 0 | — | Exit |

### Output

Files are saved with fixed names in the **current working directory**. Running the same command twice will overwrite the previous file.

### Notes

- Prompts are in **Hungarian**
- No timestamps or subfolders — keep that in mind if logging multiple devices

---

## CLOG v1.2.dev

### Overview

The full-featured edition. Connects to Cisco IOS or IOS-XE devices, auto-detects the hostname, and saves every log to a timestamped file inside a per-device folder. Includes an extended menu covering routing protocols, ARP/MAC tables, DHCP conflicts, remote backup, and NVRAM operations.

### Usage

```bash
python CLOG_V1_2.py
```

### Login Prompts

| Field | Description |
|---|---|
| Device type | `cisco_ios` or `cisco_xe` |
| Host | IP address or hostname |
| Username | SSH username |
| Password | SSH password (hidden) |
| Enable secret | Enable password, if needed (hidden, optional) |

### Menu Structure

```
Main Menu
├── 1 - DHCP Info
│   ├── 1 - DHCP bindings
│   └── 2 - DHCP conflicts
├── 2 - Interfaces
│   ├── 1 - Brief status
│   └── 2 - Full details
├── 3 - Routing
│   ├── 1 - Full routing table
│   ├── 2 - Static routes (table)
│   ├── 3 - Static routes (configured)
│   └── 4 - Dynamic routing protocols
│       ├── 1 - OSPF neighbors
│       ├── 2 - RIP database
│       ├── 3 - EIGRP neighbors
│       └── 4 - IGRP info
├── 4 - Tables
│   ├── 1 - ARP table
│   └── 2 - MAC address table
├── 5 - Device Info / Backup / NVRAM
│   ├── 1 - Version / uptime
│   ├── 2 - Local backup (text file)
│   ├── 3 - Remote backup (TFTP/FTP)
│   ├── 4 - Save running-config to NVRAM
│   └── 5 - Erase NVRAM
└── 6 - Exit
```

### Output

Logs are saved to a folder named after the detected device hostname:

```
<hostname>/
    interfaces_brief_2025-01-15_10-30-00.txt
    routing_table_2025-01-15_10-31-05.txt
    running-config_2025-01-15_10-32-10.txt
    ...
```

Each file has a header with the device name, command, and timestamp.

### Warnings

> **NVRAM Erase** permanently deletes the startup-config. The device will boot unconfigured after the next reload. A confirmation prompt is shown before execution.

> **Remote Backup** requires a reachable TFTP or FTP server. Interactive device prompts are handled automatically.

---

## Changelog

| Version | Notes |
|---|---|
| v1.2.dev | Added `getpass` for secure input; timestamped logs; per-device folders; remote backup; NVRAM ops; dynamic routing submenu; ARP/MAC tables; DHCP conflict log |
| v1.1 | Initial structured menu system |
| v1.0 Lite | Standalone lightweight edition; flat menu; Hungarian prompts |

---

## License

All rights reserved — **Byte Busters INC.**
Unauthorized distribution or modification is prohibited.
