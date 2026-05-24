# CLOG v1.2.dev - All rights reserved by Byte Busters INC.
# QCH: v1.2.dev - Added getpass functionality and better file and folder organization.

import os
import sys
import getpass
from datetime import datetime
from netmiko import ConnectHandler

# =================== Helper Functions ===================

def ensure_dir(directory):
    """Creates a directory if it doesn't exist."""
    if not os.path.exists(directory):
        os.makedirs(directory)

def get_device_info():
    return {
        "device_type": input("Device type (cisco_ios, cisco_xe): ").strip(),
        "host": input("Device IP / hostname: ").strip(),
        "username": input("Username: ").strip(),
        "password": getpass.getpass("Password: "),
        "secret": getpass.getpass("Enable secret (optional): "),
    }

def connect_device(device):
    try:
        conn = ConnectHandler(**device)
        if device["secret"]:
            conn.enable()
        return conn
    except Exception as e:
        print(f"[!] Connection failed: {e}")
        sys.exit(1)

def get_hostname(conn, fallback):
    output = conn.send_command("show run | include hostname")
    if "hostname" in output:
        return output.split()[-1]
    return fallback

def timestamps():
    now = datetime.now()
    return now.strftime("%Y-%m-%d_%H-%M-%S"), now.strftime("%Y-%m-%d %H:%M:%S")

def write_txt(hostname, filename, header, body):
    ensure_dir(hostname)
    path = os.path.join(hostname, filename)
    with open(path, "w") as f:
        f.write(header)
        f.write(body)
        f.write("\n\n========== END ==========\n")

def log_command(conn, hostname, command, label):
    ts_file, ts_pretty = timestamps()
    output = conn.send_command(command)
    filename = f"{label}_{ts_file}.txt"
    header = f"""
==============================
 Device   : {hostname}
 Command  : {command}
 Time     : {ts_pretty}
==============================

"""
    write_txt(hostname, filename, header, output)
    print(f"[+] Logged {label} -> {hostname}/{filename}")

# =================== Backup Operations ===================

def backup_running_config(conn, hostname):
    ts_file, ts_pretty = timestamps()
    output = conn.send_command("show running-config")
    filename = f"running-config_{ts_file}.txt"
    header = f"""
==============================
 Device   : {hostname}
 Backup   : running-config (Local)
 Time     : {ts_pretty}
==============================

"""
    write_txt(hostname, filename, header, output)
    print(f"[+] Running-config backed up locally -> {hostname}/{filename}")

def remote_backup(conn, hostname):
    print("\n--- Remote Backup (TFTP/FTP) ---")
    proto = input("Protocol (tftp/ftp): ").strip().lower()
    if proto not in ["tftp", "ftp"]:
        print("[-] Invalid protocol. Use 'tftp' or 'ftp'.")
        return

    server = input("Server IP address: ").strip()
    ts_file, _ = timestamps()
    dest_file = f"{hostname}_{ts_file}.cfg"
    cmd = f"copy running-config {proto}:"
    
    try:
        output = conn.send_command_timing(cmd)
        if "Address" in output:
            output += conn.send_command_timing(server)
        if "Destination" in output:
            output += conn.send_command_timing(dest_file)
        print(f"\n--- Server Response ---\n{output}")
        print(f"[+] Remote backup process completed.")
    except Exception as e:
        print(f"[!] Remote backup failed: {e}")

# =================== NVRAM Operations ===================

def write_nvram(conn, hostname):
    confirm = input("\n[!] Are you sure you want to SAVE running-config to NVRAM? (y/n): ").strip().lower()
    if confirm == "y":
        output = conn.send_command("write memory")
        print(output)
        print("[+] Configuration saved to NVRAM")
    else:
        print("[*] Operation canceled")

def erase_nvram(conn, hostname):
    confirm = input("\n[!] WARNING: This will ERASE startup-config! Continue? (y/n): ").strip().lower()
    if confirm == "y":
        output = conn.send_command("erase startup-config")
        print(output)
        print("[!] NVRAM erased! Device will not have startup config on reboot!")
    else:
        print("[*] Operation canceled")

# =================== Submenus ===================

def dynamic_routing_menu(conn, hostname):
    while True:
        print("\n--- Dynamic Routing ---")
        print("1 - OSPF")
        print("2 - RIP")
        print("3 - EIGRP")
        print("4 - IGRP")
        print("5 - Back")
        choice = input("Select protocol: ").strip()
        if choice == "1":
            log_command(conn, hostname, "show ip ospf neighbor", "ospf_neighbors")
        elif choice == "2":
            log_command(conn, hostname, "show ip rip database", "rip_database")
        elif choice == "3":
            log_command(conn, hostname, "show ip eigrp neighbors", "eigrp_neighbors")
        elif choice == "4":
            log_command(conn, hostname, "show ip igrp", "igrp_info")
        elif choice == "5":
            break
        else:
            print("[-] Invalid selection")

# =================== Main Menu ===================

def main_menu(conn, hostname):
    while True:
        print(f"\n=== CLOG v1.2.dev - Main Menu (Active: {hostname}) ===")
        print("1 - DHCP Info")
        print("2 - Interfaces")
        print("3 - Routing")
        print("4 - Tables")
        print("5 - Device Info / Backup / NVRAM")
        print("6 - Exit")
        choice = input("Select category: ").strip()

        if choice == "1":
            print("\n--- DHCP Info ---")
            print("1 - DHCP bindings")
            print("2 - DHCP conflicts")
            sub = input("Select option: ").strip()
            if sub == "1":
                log_command(conn, hostname, "show ip dhcp binding", "dhcp_bindings")
            elif sub == "2":
                log_command(conn, hostname, "show ip dhcp conflict", "dhcp_conflicts")
            else:
                print("[-] Invalid selection")

        elif choice == "2":
            print("\n--- Interfaces ---")
            print("1 - Brief status")
            print("2 - Full details")
            sub = input("Select option: ").strip()
            if sub == "1":
                log_command(conn, hostname, "show ip interface brief", "interfaces_brief")
            elif sub == "2":
                log_command(conn, hostname, "show interfaces", "interfaces_full")
            else:
                print("[-] Invalid selection")

        elif choice == "3":
            print("\n--- Routing ---")
            print("1 - Full routing table")
            print("2 - Static routes (table)")
            print("3 - Static routes (configured)")
            print("4 - Dynamic routing protocols")
            sub = input("Select option: ").strip()
            if sub == "1":
                log_command(conn, hostname, "show ip route", "routing_table")
            elif sub == "2":
                log_command(conn, hostname, "show ip route static", "static_routes_table")
            elif sub == "3":
                log_command(conn, hostname, "show run | section ^ip route", "static_routes_config")
            elif sub == "4":
                dynamic_routing_menu(conn, hostname)
            else:
                print("[-] Invalid selection")

        elif choice == "4":
            print("\n--- Tables ---")
            print("1 - ARP table")
            print("2 - MAC address table")
            sub = input("Select option: ").strip()
            if sub == "1":
                log_command(conn, hostname, "show arp", "arp_table")
            elif sub == "2":
                log_command(conn, hostname, "show mac address-table", "mac_table")
            else:
                print("[-] Invalid selection")

        elif choice == "5":
            while True:
                print("\n--- Device Info / Backup / NVRAM ---")
                print("1 - Version / uptime")
                print("2 - Local Backup (Text file)")
                print("3 - Remote Backup (TFTP/FTP)")
                print("4 - Save running-config to NVRAM")
                print("5 - Erase NVRAM")
                print("6 - Back")
                sub = input("Select option: ").strip()
                if sub == "1":
                    log_command(conn, hostname, "show version", "version_info")
                elif sub == "2":
                    backup_running_config(conn, hostname)
                elif sub == "3":
                    remote_backup(conn, hostname)
                elif sub == "4":
                    write_nvram(conn, hostname)
                elif sub == "5":
                    erase_nvram(conn, hostname)
                elif sub == "6":
                    break
                else:
                    print("[-] Invalid selection")

        elif choice == "6":
            print(f"[+] Disconnecting from {hostname}")
            conn.disconnect()
            sys.exit(0)
        else:
            print("[-] Invalid selection")

# =================== Entry Point ===================

def main():
    device = get_device_info()
    conn = connect_device(device)
    hostname = get_hostname(conn, device["host"])
    print(f"[+] Connected to {hostname}")
    main_menu(conn, hostname)

if __name__ == "__main__":
    main()
