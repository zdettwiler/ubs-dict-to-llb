# TODO
# - show tags (verses or chapter references)
# - show verses sample ??
# - repalce "e.. " and ". ."
# - add licence cc ubs

import sys
from datetime import datetime
import os
import json
import csv
import re
import string

BOOKS = {
    "001": "Genèse",
    "002": "Exode",
    "003": "Lévitique",
    "004": "Nombres",
    "005": "Deutéronome",
    "006": "Josué",
    "007": "Juges",
    "008": "Ruth",
    "009": "1Samuel",
    "010": "2Samuel",
    "011": "1Rois",
    "012": "2Rois",
    "013": "1Chroniques",
    "014": "2Chroniques",
    "015": "Esdras",
    "016": "Néhémie",
    "017": "Esther",
    "018": "Job",
    "019": "Psaumes",
    "020": "Proverbes",
    "021": "Ecclésiaste",
    "022": "Cantique",
    "023": "Ésaïe",
    "024": "Jérémie",
    "025": "Lamentations",
    "026": "Ézéchiel",
    "027": "Daniel",
    "028": "Osée",
    "029": "Joël",
    "030": "Amos",
    "031": "Abdias",
    "032": "Jonas",
    "033": "Michée",
    "034": "Nahum",
    "035": "Habacuc",
    "036": "Sophonie",
    "037": "Aggée",
    "038": "Zacharie",
    "039": "Malachie",
    "040": "Matthieu",
    "041": "Marc",
    "042": "Luc",
    "043": "Jean",
    "044": "Actes",
    "045": "Romains",
    "046": "1Corinthiens",
    "047": "2Corinthiens",
    "048": "Galates",
    "049": "Éphésiens",
    "050": "Philippiens",
    "051": "Colossiens",
    "052": "1Thessaloniciens",
    "053": "2Thessaloniciens",
    "054": "1Timothée",
    "055": "2Timothée",
    "056": "Tite",
    "057": "Philémon",
    "058": "Hébreux",
    "059": "Jacques",
    "060": "1Pierre",
    "061": "2Pierre",
    "062": "1Jean",
    "063": "2Jean",
    "064": "3Jean",
    "065": "Jude",
    "066": "Apocalypse"
}

def clean_parts_of_speech_all(text: str) -> str:
    if not text:
        return ""
    match text:
        case "ab":
            return "adj."
        case "aj":
            return "adj."
        case "np":
            return "n.pr."
        case "np":
            return "n.sg."
        case "pd":
            return "pron.dén."
        case "cj":
            return "conj."
        case "ij":
            return "intj"
        case "ng":
            return "nég."
        case "pp":
            return "pron.pers."
        case "ir":
            return "inter."
        case "pr":
            return "prép."
        case "nsc":
            return "n.c."
        case "nsf":
            return "n.f."
        case "nsm":
            return "n.m."
        case "nsfp":
            return "n.f.pl."
        case _:
            return text
    return text

def clean_lex_form(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"verb ", r"", text)

    text = re.sub(r"\(passive\)", r"pass.", text)
    text = re.sub(r"-?ptcp", r" ptc pass.", text)
    text = re.sub(r"-?ptca", r" ptc", text)
    text = re.sub(r"ptc\.act", r"ptc", text)
    text = re.sub(r"inf\.cs", r"inf cst", text)
    text = re.sub(r"vb(hif|hof|haf|hit|nif)-?", r"\1", text)
    text = re.sub(r"vb(piel|pual|peal)-?", r"\1", text)
    text = re.sub(r"vbqal-?", r"qal", text)

    text = re.sub(r"qal", r"Qal", text)
    text = re.sub(r"nif", r"Nif", text)
    text = re.sub(r"hif", r"Hif", text)
    text = re.sub(r"hof", r"Hof", text)
    text = re.sub(r"hit", r"Hit", text)
    text = re.sub(r"haf", r"Haf", text)
    text = re.sub(r"haf'el", r"Haf", text)
    text = re.sub(r"pi", r"Pi", text)
    text = re.sub(r"piel", r"Pi", text)
    text = re.sub(r"pual", r"Pu", text)
    text = re.sub(r"pu'al", r"Pu", text)
    text = re.sub(r"peal", r"Pe", text)
    text = re.sub(r"pe'al", r"Pe", text)
    text = re.sub(r"pa[^s]", r"Pa", text)
    text = re.sub(r"etpa''al", r"Etp", text)
    return text

def repl_ref(match):
    ref = match.group(1)
    book_code = ref[:3]
    chap_code = ref[3:6]
    verse_code = ref[6:9]
    book_name = BOOKS.get(book_code, f"Book{book_code}")
    chap = str(int(chap_code))
    verse = str(int(verse_code))
    return f"{book_name} {chap}.{verse}"

def clean_text(text: str) -> str:
    if not text:
        return ""

    # biblical references
    text = re.sub(r"\{S:(\d{12,})\}", repl_ref, text)
    # delete notes
    text = re.sub(r"\{N:([^<>{]+)\}", r"", text)
    # domains
    text = re.sub(r"\{D:([^<>{]+)\}", r"\1", text)
    # links
    text = re.sub(r"\{L:([^<>{]+)<[^>]+>\}", r"\1", text)
    text = re.sub(r"\{L:([^<>{]+)\}", r"\1", text)
    text = re.sub(r"\{A:([^<>{]+)\}", r"\1", text)
    text = re.sub(r"\{L:David<.*>\}", "David", text)
    text = re.sub(r"\{([^<>{]+)\}", r"\1", text)
    # others
    text = re.sub(r"\|i(.*?)\|i\*", r"<i>\1</i>", text)
    # typography
    text = re.sub(r"([^\s]);", r"\1&nbsp;;", text)
    text = re.sub(r"[\s];", r"&nbsp;;", text)
    text = re.sub(r"([^\s]):", r"\1&nbsp;:", text)
    text = re.sub(r"([≈=]) ", r"\1&nbsp;", text)
    text = re.sub(r"([?!])", r"&nbsp;\1", text)
    text = re.sub(r"[\s]:", r"&nbsp;:", text)
    text = re.sub(r"[\s]\.", r".", text)
    text = re.sub(r"► ", r"►&nbsp;", text)
    text = re.sub(r"◄ ", r"◄&nbsp;", text)
    text = re.sub(r"\s?\\n$", r".", text)

    return text

def decode_reference(ref: str) -> str:
    book_code = ref[:3]
    chap_code = ref[3:6]
    verse_code = ref[6:9]

    book_name = BOOKS.get(book_code, f"Book{book_code}")
    if len(sys.argv) > 1 and sys.argv[1].lower() == "gr":
        book_num = str(int(book_code)-39).zfill(2)
    elif len(sys.argv) > 1 and sys.argv[1].lower() == "he":
        book_num = str(int(book_code)).zfill(2)
    else:
        print("Erreur: pas assez d'arguments (au moins gr/he)")
        sys.exit()

    if book_code == "019":  # Psaumes
        chap = str(int(chap_code)).zfill(3)
    else:
        chap = str(int(chap_code)).zfill(2)

    verse = str(int(verse_code))

    return f"{TAG_PREFIX}::{book_num}_{book_name}::{chap}::{verse}"

def safe_join(values, key=None):
    """
    Joins list elements into a string, handling dicts if needed.
    If key is provided, extracts that field from dicts.
    """
    if not values:
        return ""
    result = []
    for v in values:
        if isinstance(v, dict):
            if key and key in v:
                result.append(str(v[key]))
            elif "Content" in v:
                result.append(str(v["Content"]))
            else:
                result.append(str(v))
        else:
            result.append(str(v))
    return "; ".join(result)

def format_domain(entries, css_class):
    """Formatte DomainSource/Domain pour LEXDomains ou LEXCoreDomains."""
    if not entries:
        return ""
    parts = []
    for dom in entries:
        src = dom.get("DomainSource", "")
        val = dom.get("Domain", "")
        if src and val:
            parts.append(f"{src} &gt; {val}")
        elif src:
            parts.append(src)
        elif val:
            parts.append(val)
    if parts:
        return f'<span class="{css_class}">{"; ".join(parts)}</span> '
    return ""

def process_entry(data: dict):
    lemma = data.get("Lemma", "")
    alternate = safe_join(data.get("AlternateLemmas", []))
    strongs = safe_join(data.get("StrongCodes", []))
    main_id = data.get("MainId", "")

    baseforms = data.get("BaseForms", [])
    parts_of_speech_all = []
    definitions = []
    gloss = []
    references = []

    for form_index, baseform in enumerate(baseforms, start=1):
        parts_of_speech_form = baseform.get("PartsOfSpeech", [])
        pos = ""
        if parts_of_speech_form and len(parts_of_speech_form) > 0:
            pos = clean_parts_of_speech_all(parts_of_speech_form[0])
            parts_of_speech_all.append(pos)

        if len(baseforms) > 1:
            definitions.append(f'<span class="formNumber">({form_index})</span> <span class="partsOfSpeech">{pos}</span>')

        sense_counter = 0

        for meaning in baseform.get("LEXMeanings", []):
            collocations = meaning.get("LEXCollocations") or []
            colloc_txt = ""
            if collocations:
                colloc_txt = f'<span class="collocation">{clean_text(", ".join(map(str, collocations)))}</span> '
            senses = meaning.get("LEXSenses", []) or []
            for j, sense in enumerate(senses):
                if sense_counter < 26:
                    letter = string.ascii_lowercase[sense_counter]
                    label = f"[{letter}]"
                else:
                    label = f"[{sense_counter + 1}]"

                lex_forms = meaning.get("LEXForms") or []
                cleaned_forms = []
                for lf in lex_forms:
                    # lf = re.sub(r"^(verb|name|adj|adv)\s+", "", lf.strip(), flags=re.IGNORECASE)
                    cleaned_forms.append(clean_lex_form(lf))
                forms_txt = ""
                if cleaned_forms and cleaned_forms[0]:
                    forms_txt = f'({", ".join(cleaned_forms)}) '
                    # forms_txt = f'<span class="forms">({", ".join(cleaned_forms)})</span> '

                dshort = clean_text(sense.get("DefinitionShort", ""))
                dlong = clean_text(sense.get("DefinitionLong", ""))
                glosses_raw = ", ".join(map(str, sense.get("Glosses", [])))
                glosses = clean_text(glosses_raw)

                part = f'<p class="sense"><span class="meaningNumber">{label}</span> '
                domains_txt = format_domain(sense.get("LEXDomains", []), "lexDomains")
                coredomains_txt = format_domain(sense.get("LEXCoreDomains", []), "lexCoredomains")
                part += domains_txt + coredomains_txt

                if forms_txt:
                    part += forms_txt
                if j == 0 and colloc_txt:
                    part += colloc_txt
                part += f'<span class="definition">{dshort}. {dlong}</span>'
                if glosses:
                    gloss.append(forms_txt + glosses)
                    part += f'<span class="glosse">{glosses}</span>'
                part += "</p>"

                definitions.append(part)
                sense_counter += 1

            for ref in meaning.get("LEXReferences", []):
                references.append(decode_reference(ref))

    return {
        "Lemma": lemma,
        "AlternateLemmas": alternate,
        "PartsOfSpeech": ", ".join(parts_of_speech_all),
        "StrongCodes": strongs,
        "Glosses": "; ".join(gloss),
        "Definitions": "".join(definitions),
        # "References": " ".join(sorted(set(references))),
        # "Occurrences": len(references),
        # "MarbleMainId": main_id
    }


def main():
    rows = []
    if len(sys.argv) == 3:
        if sys.argv[2].lower() == "multiplejson":
            files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".json")]
            for fname in files:
                path = os.path.join(INPUT_DIR, fname)
                try:
                    with open(path, encoding="utf-8") as f:
                        row = process_entry(json.load(f))
                        rows.append(row)
                except Exception as e:
                    print(f"⚠️ Erreur sur {entry.get('Lemma', '???')}: {e}")
        else:
            print("Erreur: mauvais arguments (multiplejson)")
            sys.exit()
    else:
        with open(INPUT_FILE, encoding="utf-8") as f:
            data = json.load(f)  # <-- data est une LISTE d’objets
        for entry in data:
            try:
                row = process_entry(entry)
                rows.append(row)
            except Exception as e:
                print(f"⚠️ Erreur sur {entry.get('Lemma', '???')}: {e}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "StrongCodes",
            "Lemma",
            "AlternateLemmas",
            "Glosses",
            "PartsOfSpeech",
            "Definitions",
            "Occurrences",
            "MarbleMainId",
            "References"
        ])
        writer.writerows(rows)

    print(f"✔ Export terminé : {OUTPUT_FILE} ({len(rows)} entrées)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Erreur: pas assez d'arguments (gr/he)")
        sys.exit()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if sys.argv[1].lower() == "he":
        INPUT_FILE = "UBSHebrewDic-v0.9.1-fr.JSON"
        INPUT_DIR = "lemmas_hebrew"
        OUTPUT_FILE = f"./lemmas_hebrew_{timestamp}.csv"
        TAG_PREFIX = "SDBH"
    elif sys.argv[1].lower() == "gr":
        INPUT_FILE = "UBSGreekNTDic-v1.0-fr.JSON"
        INPUT_DIR = "lemmas_greek"
        OUTPUT_FILE = f"./lemmas_greek_{timestamp}.csv"
        TAG_PREFIX = "SDBG"
    else:
        print("Erreur: mauvais arguments (gr/he)")
        sys.exit()

    main()
