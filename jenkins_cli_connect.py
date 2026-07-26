#!/usr/bin/env python3
import os
import subprocess
import sys
import urllib.request

TARGET  = "http://localhost:8080"
CLI_JAR = r"C:\Users\jonat\Documents\ESAME\jenkins-cli.jar"

def scarica_jar():
    if os.path.exists(CLI_JAR):
        print(f"[*] CLI già presente: {CLI_JAR}")
        return
    print("[*] Scarico jenkins-cli.jar da Jenkins locale...")
    url = f"{TARGET}/jnlpJars/jenkins-cli.jar"
    try:
        urllib.request.urlretrieve(url, CLI_JAR)
        print(f"[+] Scaricato in: {CLI_JAR}")
    except Exception as e:
        print(f"[-] Download fallito: {e}")
        sys.exit(1)

def apri_cli():
    print(f"[*] Connesso a {TARGET} — digita un comando Jenkins (es. help, who-am-i) o 'exit' per uscire.\n")
    while True:
        try:
            comando = input("jenkins-cli> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[*] Uscita.")
            break
        if not comando:
            continue
        if comando.lower() in ("exit", "quit"):
            print("[*] Uscita.")
            break
        args = comando.split()
        result = subprocess.run(
            ["java", "-jar", CLI_JAR, "-s", TARGET] + args,
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if result.stdout.strip():
            print(result.stdout)
        if result.stderr.strip():
            print(result.stderr)

if __name__ == "__main__":
    scarica_jar()
    apri_cli()
