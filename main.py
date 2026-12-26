#!/usr/bin/env python3
"""SHERLOCK-X: consent-based OSINT and browser diagnostics toolkit."""
from modules.ip_lookup import run_ip_lookup
from modules.phone_lookup import run_phone_lookup
from modules.browser_info import run_browser_diagnostics

GREEN = "\033[92m"
RESET = "\033[0m"

def banner():
    print(f"""{GREEN}
  ____  _  _ _____ ____  _      ___   ____ _  __
 / ___|| || | ____|  _ \\| |    / _ \\ / ___| |/ /
 \\___ \\| || |  _| | |_) | |   | | | | |   | ' /
  ___) |__   _|___|  _ <| |___| |_| | |___| . \\
 |____/   |_| |____|_| \\_\\_____\\___/ \\____|_|\\_\\
                 X
{RESET}""")
    print(f"{GREEN}  SHERLOCK-X | Termux OSINT Toolkit{RESET}")
    print("  Use only with information and devices you are authorized to inspect.")

def main():
    while True:
        banner()
        print("""
 [1] IP intelligence
 [2] Phone number metadata
 [3] Browser diagnostics (consent-based, port 3333)
 [0] Exit
""")
        choice = input("SHERLOCK-X > ").strip()
        if choice == "1":
            run_ip_lookup()
        elif choice == "2":
            run_phone_lookup()
        elif choice == "3":
            run_browser_diagnostics()
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid option.")
        input("\nPress Enter to return to the menu...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting SHERLOCK-X.")
