# CLOG - Cisco Logging and Observation Gadget
# Version: 1.0 - Lite
import getpass
from netmiko import ConnectHandler

def main():
    # Eszköz adatok bekérése
    print("--- Bejelentkezési adatok ---")
    device = {
        "device_type": "cisco_ios",
        "host":        input("IP cím:    "),
        "username":    input("Felhasználó: "),
        "password":    getpass.getpass("Jelszó:      "),
        "secret":      getpass.getpass("Enable (Secret): "),
    }

    try:
        print("\nCsatlakozás folyamatban...")
        net = ConnectHandler(**device)
        net.enable() # Biztos ami biztos, lépjünk be privileged módba
        print("Sikeresen csatlakozva!\n")

        # Menü parancsok
        cmds = {
            "1": ("show ip int brief", "interface_log.txt"),
            "2": ("show ip route",     "route_log.txt"),
            "3": ("show run",          "config_backup.txt"),
            "4": ("show ip dhcp binding",      "dhcp_bindings.txt"),
            "5": ("show version", "version_info.txt")
        }

        while True:
            print("-" * 30)
            print("1: Interfészek (Rövid)")
            print("2: Routing tábla")
            print("3: Futó Konfiguráció")
            print("4: DHCP Bindings")
            print("5: Verzió infó")
            print("0: Kilépés")
            print("-" * 30)
            
            val = input("Választás: ")

            if val == "0":
                print("Kilépés...")
                break
            
            if val in cmds:
                command, filename = cmds[val]
                print(f"Lekérés: {command}...")
                
                out = net.send_command(command)

                # Mentés a megadott fájlnévvel
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(out)
                
                print(f"Kész! Mentve ide: {filename}")
            else:
                print("Érvénytelen választás, próbáld újra!")

        net.disconnect()

    except Exception as e:
        print(f"\n[HIBA]: {e}")

if __name__ == "__main__":
    main()