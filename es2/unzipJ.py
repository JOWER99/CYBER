# Libreria per aprire ZIP cifrati con ZipCrypto e AES (più affidabile di zipfile standard)
import pyzipper
# Libreria standard per leggere i metadati grezzi dell'header ZIP (usata solo per ANALIZZA_ZIP)
# zipfile non interpreta la cifratura, quindi mostra il compress_type reale (99 = AES)
import zipfile
# Per operazioni sul filesystem (percorsi assoluti, ecc.)
import os
# Per leggere gli argomenti passati da riga di comando
import sys
# Per generare tutte le combinazioni possibili di caratteri (brute-force)
import itertools
# Per eliminare la cartella temporanea dopo il brute-force
import shutil


def ANALIZZA_ZIP(percorso_zip: str) -> str:
    """
    Analizza il tipo di cifratura usata nel file ZIP.
    Restituisce: 'AES', 'ZipCrypto', 'nessuna' oppure 'errore'

    IMPORTANTE: usa zipfile standard (NON pyzipper) per leggere i metadati grezzi.
    pyzipper normalizza internamente AES e ZipCrypto, rendendo impossibile distinguerli.
    zipfile standard invece legge compress_type direttamente dall'header:
    - 99  = AES-256 (nuovo formato WinZip/7-Zip)
    - altro valore + flag cifrato = ZipCrypto (vecchio formato legacy)
    """
    try:
        # Si usa zipfile standard appositamente per leggere i metadati grezzi
        with zipfile.ZipFile(percorso_zip) as zf:
            for info in zf.infolist():
                # Salta le cartelle (finiscono con '/'), non sono mai cifrate
                if info.filename.endswith('/'):
                    continue

                print(f"  File: {info.filename}")
                print(f"  Metodo compressione: {info.compress_type}")
                print(f"  Flag bits: {info.flag_bits}")

                # flag_bits & 0x1 = il file è cifrato
                if not (info.flag_bits & 0x1):
                    print("  Cifratura: nessuna")
                    return "nessuna"

                # compress_type == 99 indica AES nelle specifiche ZIP
                if info.compress_type == 99:
                    print("  Cifratura: AES (nuovo formato WinZip/7-Zip)")
                    return "AES"
                else:
                    print("  Cifratura: ZipCrypto (vecchio formato legacy)")
                    return "ZipCrypto"

        # Se arriviamo qui lo ZIP contiene solo cartelle vuote
        return "nessuna"

    except Exception as e:
        print(f"Errore analisi ZIP: {e}")
        return "errore"


def CERCA_PASSWORD_bruteForce(percorso_zip: str, lunghezza_massima: int) -> str | None:
    """
    Tenta di trovare la password di un file ZIP provando tutte le combinazioni
    possibili di caratteri (cifre + lettere minuscole), dalla lunghezza 1
    fino a lunghezza_massima.
    Usa una cartella temporanea per i test, che viene pulita alla fine.
    """
    print(f"[*] Avvio attacco brute-force su '{percorso_zip}'...")

    # Cartella temporanea usata solo per testare le password, verrà eliminata alla fine
    cartella_temp = "estratti_temp"

    # Ciclo esterno: prova password di lunghezza crescente (1, 2, 3, ...)
    for length in range(1, lunghezza_massima + 1):
        # Genera tutte le combinazioni di 'length' caratteri dall'alfabeto scelto
        # itertools.product è come un contatore: 'aa', 'ab', 'ac', ... 'zz'
        for password_tuple in itertools.product("0123456789abcdefghijklmnopqrstuvwxyz", repeat=length):
            # Unisce la tupla di caratteri in una stringa unica
            password = ''.join(password_tuple)
            try:
                # Apre il file ZIP con pyzipper e tenta l'estrazione nella cartella temporanea
                # pwd= vuole bytes, quindi si codifica la stringa in UTF-8
                with pyzipper.AESZipFile(percorso_zip) as zf:
                    zf.extractall(path=cartella_temp, pwd=password.encode("utf-8"))
                # Se extractall non solleva eccezioni, la password è corretta
                print(f"[+] Password trovata: {password}")
                # Elimina la cartella temporanea ora che abbiamo la password
                if os.path.exists(cartella_temp):
                    shutil.rmtree(cartella_temp)
                return password
            except RuntimeError:
                # RuntimeError = password sbagliata, si passa alla successiva
                continue
            except Exception:
                # Qualsiasi altro errore (file corrotto, ecc.) viene ignorato
                # e si continua con la password successiva
                continue

    # Pulizia cartella temporanea anche in caso di fallimento
    if os.path.exists(cartella_temp):
        shutil.rmtree(cartella_temp)

    print("[-] Nessuna password trovata.")
    return None


def CERCA_PASSWORD_list(percorso_zip: str, file_password: str = "password.txt", cartella_output: str = "estratti") -> str | None:    
    """
    Tenta di trovare la password di un file ZIP usando una wordlist,
    cioè un file di testo con una password per riga.
    È molto più veloce del brute-force perché prova solo password comuni.
    """
    # Legge tutte le password dalla wordlist
    try:
        with open(file_password, "r", encoding="utf-8", errors="ignore") as f:
            # splitlines() divide il testo in una lista di righe
            passwords = f.read().splitlines()
    except FileNotFoundError:
        print(f"Errore: wordlist '{file_password}' non trovata.")
        return None

    print(f"[*] Avvio attacco su '{percorso_zip}' con {len(passwords)} password...")

    # enumerate(passwords, 1) fornisce sia l'indice (partendo da 1) che il valore
    for i, password in enumerate(passwords, 1):
        # strip() rimuove spazi e caratteri invisibili a inizio/fine riga
        password = password.strip()
        # Salta le righe vuote
        if not password:
            continue
        try:
            # Tenta l'estrazione con la password corrente direttamente nella cartella finale
            # Nel dizionario non serve la cartella temporanea perché la password
            # viene trovata rapidamente e l'estrazione è quella definitiva
            with pyzipper.AESZipFile(percorso_zip) as zf:
                zf.extractall(path=cartella_output, pwd=password.encode("utf-8"))
            # Se non ci sono eccezioni, la password è quella giusta
            print(f"[+] Password trovata: {password}  (tentativo {i})")
            return password
        except RuntimeError:
            # Password errata, si prova la successiva
            continue
        except Exception:
            # Errore generico, si continua comunque
            continue

    print("[-] Nessuna password trovata.")
    return None


# Punto di ingresso dello script: viene eseguito solo se il file viene lanciato
# direttamente (non importato come modulo)
if __name__ == "__main__":
    # Controlla che sia stato passato almeno il percorso del file ZIP
    if len(sys.argv) < 2:
        print(f"Uso: python {sys.argv[0]} <file.zip> [wordlist.txt] [output_folder]")
        sys.exit(1)

    # sys.argv[0] = nome dello script
    # sys.argv[1] = primo argomento (obbligatorio): percorso del file ZIP
    percorso_zip = sys.argv[1]
    # sys.argv[2] = secondo argomento (opzionale): wordlist, default "password.txt"
    file_password = sys.argv[2] if len(sys.argv) > 2 else "password.txt"
    # sys.argv[3] = terzo argomento (opzionale): cartella di output, default "estratti"
    cartella_output = sys.argv[3] if len(sys.argv) > 3 else "estratti"

    print(f"File ZIP: {percorso_zip}")
    print(f"Wordlist: {file_password}")
    print(f"Cartella output: {cartella_output}")


     # --- Analisi del formato ZIP ---
    # Prima di tutto si rileva il tipo di cifratura usata nel file
    formato = ANALIZZA_ZIP(percorso_zip)
    if formato == "nessuna":
        # Il file non è cifrato: estrazione diretta senza password
        print("[*] Il file ZIP non è cifrato, estrazione diretta...")
        with pyzipper.AESZipFile(percorso_zip) as zf:
            zf.extractall(path=cartella_output)
        print(f"Estrazione completata. Output: {os.path.abspath(cartella_output)}")
        sys.exit(0)
    elif formato == "errore":
        # Impossibile analizzare il file, probabilmente corrotto
        print("[!] Impossibile analizzare il file ZIP. Potrebbe essere corrotto.")
        sys.exit(1)
    elif formato == "AES":
        # Nuovo formato AES-256, usato da 7-Zip e WinZip moderno
        print("[*] Formato rilevato: AES-256 (nuovo formato)")
    else:
        # Vecchio formato ZipCrypto, vulnerabile a falsi positivi (gestito da pyzipper)
        print("[*] Formato rilevato: ZipCrypto (vecchio formato legacy)")




    # --- Attacco a dizionario e brute-force ---    

    # Prima si tenta l'attacco a dizionario (più veloce)
    password_trovata = CERCA_PASSWORD_list(percorso_zip, file_password, cartella_output)

    if password_trovata:
        print(f"\nEstrazione completata. Output: {os.path.abspath(cartella_output)}")
    else:
        # Se il dizionario fallisce, si offre il brute-force (più lento ma esaustivo)
        print("\nNessuna password trovata con il dizionario.")
        risposta = input("Vuoi provare con brute-force? (s/n): ").strip().lower()
        if risposta == "s":
            lunghezza = int(input("Lunghezza massima: "))
            password_trovata = CERCA_PASSWORD_bruteForce(percorso_zip, lunghezza)
            if password_trovata:
                # Password trovata: estrazione definitiva nella cartella finale
                with pyzipper.AESZipFile(percorso_zip) as zf:
                    zf.extractall(path=cartella_output, pwd=password_trovata.encode("utf-8"))
                print(f"\nEstrazione completata. Output: {os.path.abspath(cartella_output)}")
            else:
                print("\nEstrazione fallita.")