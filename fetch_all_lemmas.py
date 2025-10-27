#!/usr/bin/env python3
# fetch_lemmas.py
import requests, json, os, time, sys, re

API_URL = "https://hgzmp500wc.execute-api.us-east-1.amazonaws.com/lemma"
OUT_DIR_HEBREW = "lemmas_hebrew"
OUT_DIR_GREEK = "lemmas_greek"

START = 1
END_HEBREW = 7964
END_GREEK = 5507
SLEEP = 0.1
DB_NAME_HEBREW = "SDBH"
DB_NAME_GREEK = "SDBG"
LOG_FILENAME_HEBREW = "lemmas_hebrew_fetch_log.txt"
LOG_FILENAME_GREEK = "lemmas_greek_fetch_log.txt"
INDEX_FILENAME_HEBREW = "lemmas_hebrew_index.json"
INDEX_FILENAME_GREEK = "lemmas_greek_index.json"

MAIN_ID_LIST = []
MAIN_ID_LIST = [4721, 4761, 4877]

def main_id_from_int(i: int) -> str:
    # mainId = 6 chiffres (avec zfill) + 9 zéros -> 15 caractères au total
    return f"{i:06d}000000000"

def sanitize_filename(s: str) -> str:
    s = s or "UNKNOWN"
    return re.sub(r'[\\/:*?"<>|]+', "_", s)

def fetch_entry(main_id: str, debug: bool=False):
    payload = {
        "lemma": "",   # on peut laisser vide quand on fournit mainId
        "lng": "fr",
        "mainId": main_id,
        "includeImage": False,
        "includeReferences": True,
        "dbVersion": DB_NAME
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "marble-anki-export/1.0"
    }
    r = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    if debug:
        print("== REQUEST ==", json.dumps(payload, ensure_ascii=False))
        print("STATUS", r.status_code)
        print("HEADERS:", r.headers.get("content-type"))
        print("BODY (first 1000 chars):")
        print(r.text[:1000])
    if r.status_code != 200:
        return None, r
    try:
        j = r.json()
    except ValueError:
        return None, r
    dictData = j.get("dictData")
    return dictData, r

def run(start: int, end: int, test_only: bool=False):
    saved = []
    if len(MAIN_ID_LIST) > 0:
        MAIN_ID_RANGE = MAIN_ID_LIST
    else:
        MAIN_ID_RANGE = range(start, end + 1)
    with open(LOG_FILENAME, "w", encoding="utf-8") as logf:
        for i in MAIN_ID_RANGE:
            main_id = main_id_from_int(i)
            try:
                # active debug=True pour quelques premiers i si tu veux inspecter
                debug_flag = (i <= 2 and test_only)  # si test_only, show debug for first 2
                data, resp = fetch_entry(main_id, debug=debug_flag)
                if data:
                    lemma = data.get("Lemma", "UNKNOWN")
                    fname = f"{main_id}_{sanitize_filename(lemma)}.json"
                    path = os.path.join(OUT_DIR, fname)
                    with open(path, "w", encoding="utf-8") as fw:
                        json.dump(data, fw, ensure_ascii=False, indent=2)
                    print(f"✔ Saved {i}/{end} — {main_id} — {lemma}")
                    saved.append(path)
                else:
                    # log info utile pour debugging
                    status = resp.status_code if resp is not None else "NoResponse"
                    short_body = (resp.text[:1000] if (resp is not None and hasattr(resp, 'text')) else "")
                    logf.write(f"No data for {main_id} (status={status})\n")
                    if short_body:
                        logf.write(short_body + "\n\n")
                    print(f"⚠ No data for {main_id} (i={i})")
            except Exception as e:
                logf.write(f"ERROR {main_id}: {e}\n")
                print(f"❌ Error for {main_id}: {e}")
            if test_only:
                break
            time.sleep(SLEEP)
    # sauvegarde un index simple
    with open(INDEX_FILENAME, "w", encoding="utf-8") as idxf:
        json.dump(saved, idxf, ensure_ascii=False, indent=2)
    print("Terminé. Entrées sauvegardées:", len(saved))
    print("Voir fetch_log.txt pour les entrées manquantes / les erreurs.")

if __name__ == "__main__":
    # usage:
    # python3 fetch_lemmas.py gr/he           # lance tout (START..END)
    # python3 fetch_lemmas.py gr/he test      # teste un ID ou deux et affiche le JSON brut
    if len(sys.argv) > 1 and sys.argv[1].lower() == "gr":
        DB_NAME = DB_NAME_GREEK
        END = END_GREEK
        LOG_FILENAME = LOG_FILENAME_GREEK
        INDEX_FILENAME = INDEX_FILENAME_GREEK
        OUT_DIR = OUT_DIR_GREEK
    elif len(sys.argv) > 1 and sys.argv[1].lower() == "he":
        DB_NAME = DB_NAME_HEBREW
        END = END_HEBREW
        LOG_FILENAME = LOG_FILENAME_HEBREW
        INDEX_FILENAME = INDEX_FILENAME_HEBREW
        OUT_DIR = OUT_DIR_HEBREW
    else:
        print("Erreur: pas assez d'arguments (au moins gr/he)")
        sys.exit()

    os.makedirs(OUT_DIR, exist_ok=True)

    if len(sys.argv) > 2 and sys.argv[2].lower() == "test":
        print("Mode test : requête sur les premiers ids (debug ON)")
        run(1, 2, test_only=True)
    else:
        run(START, END, test_only=False)
