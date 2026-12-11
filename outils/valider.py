"""Vérifie messages.json avant publication (lancé aussi par GitHub Actions).

    python outils/valider.py messages.json

L'application Moltazem applique les mêmes règles : un fichier refusé ici
serait ignoré par les téléphones.
"""

import json
import re
import sys

FORMAT = 1
USAGES = {"notifEntree", "notifManquee", "carteDuJour"}
PRIERES = {"Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"}
LANGUES = ("ar", "fr", "en")
LONGUEUR_MAX = 400
RAPPELS_MAX = 500
CODE = re.compile(r"^[A-Z][A-Z0-9]{0,9}$")
# Du texte seulement : ni lien, ni balise.
INTERDIT = re.compile(r"(https?://|www\.|<[a-zA-Z/])")


def erreurs(contenu):
    if not isinstance(contenu, dict):
        yield "le fichier doit contenir un objet JSON"
        return
    if contenu.get("format") != FORMAT:
        yield f"« format » doit valoir {FORMAT}"
    if not isinstance(contenu.get("version"), int) or contenu["version"] < 1:
        yield "« version » doit être un entier ≥ 1 (à augmenter à chaque modification)"
    rappels = contenu.get("rappels")
    if not isinstance(rappels, list) or not rappels:
        yield "« rappels » doit être une liste non vide"
        return
    if len(rappels) > RAPPELS_MAX:
        yield f"au plus {RAPPELS_MAX} rappels"
    vus = set()
    for i, r in enumerate(rappels):
        ou = f"rappel n° {i + 1}"
        if not isinstance(r, dict):
            yield f"{ou} : doit être un objet"
            continue
        code = r.get("code")
        if not isinstance(code, str) or not CODE.match(code):
            yield f"{ou} : « code » invalide (ex. V12, H3, S5)"
        elif code in vus:
            yield f"{ou} : code {code} en double"
        else:
            vus.add(code)
            ou = code
        for langue in LANGUES:
            yield from _texte(r.get(langue), f"{ou}.{langue}")
        source = r.get("source")
        if source is not None:
            if not isinstance(source, dict):
                yield f"{ou} : « source » doit être un objet ou null"
            else:
                for langue in LANGUES:
                    yield from _texte(source.get(langue), f"{ou}.source.{langue}")
        usages = r.get("usages")
        if (
            not isinstance(usages, list)
            or not usages
            or not set(usages) <= USAGES
        ):
            yield f"{ou} : « usages » parmi {sorted(USAGES)}"
        prieres = r.get("prieres")
        if prieres is not None and (
            not isinstance(prieres, list) or not set(prieres) <= PRIERES
        ):
            yield f"{ou} : « prieres » null ou parmi {sorted(PRIERES)}"
        if not isinstance(r.get("verifie"), bool):
            yield f"{ou} : « verifie » doit valoir true ou false"


def _texte(valeur, ou):
    if not isinstance(valeur, str) or not valeur.strip():
        yield f"{ou} : texte manquant"
    elif len(valeur) > LONGUEUR_MAX:
        yield f"{ou} : plus de {LONGUEUR_MAX} caractères"
    elif INTERDIT.search(valeur):
        yield f"{ou} : liens et balises interdits"


def main():
    chemin = sys.argv[1] if len(sys.argv) > 1 else "messages.json"
    try:
        with open(chemin, encoding="utf-8") as f:
            contenu = json.load(f)
    except (OSError, ValueError) as e:
        print(f"Illisible : {e}")
        return 1
    liste = list(erreurs(contenu))
    for e in liste:
        print(f"- {e}")
    if liste:
        print(f"{len(liste)} erreur(s) : fichier refusé.")
        return 1
    rappels = contenu["rappels"]
    verifies = sum(1 for r in rappels if r["verifie"])
    print(
        f"OK : version {contenu['version']}, {len(rappels)} rappels "
        f"({verifies} vérifiés)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
