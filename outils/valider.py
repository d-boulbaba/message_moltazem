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
MESSAGES_MAX = 500
# Variables remplacées par l'application, par catégorie de message : un texte
# doit les employer toutes, et aucune autre.
CATEGORIES = {
    "confirmation": set(),
    "priereManquee": set(),
    "objectifAtteint": set(),
    "nouveauRecord": {"duree"},
    "serieEnCours": {"duree"},
    "retourApresPause": set(),
    "notifRelance": {"priere"},
    "notifRelanceDerniere": {"priere"},
    "notifRelanceParfaite": {"priere"},
    "notifRelanceSerie": {"duree", "priere"},
    "notifManquee": {"priere"},
    "notifManqueeSerie": {"duree", "priere"},
    "notifVendredi": set(),
    "notifBilan": set(),
    "notifJeune": set(),
}
# Catégories dont chaque message a un rôle fixe, désigné par son code : on
# peut en modifier le texte, pas en ajouter.
CODES_FIXES = {
    "notifVendredi": {"notifJumuaTitre", "notifJumuaCorps", "notifJumuaHadith"},
    "notifBilan": {"notifBilanParfait", "notifBilanPareil", "notifBilanMoins"},
    "notifJeune": {"notifJeuneCorps", "notifRamadanTitre", "notifRamadanCorps"},
}
CODE_MESSAGE = re.compile(r"^[a-zA-Z][a-zA-Z0-9]{0,40}$")
VARIABLE = re.compile(r"\{(\w*)\}")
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

    yield from _messages(contenu.get("messages"))


def _messages(messages):
    if messages is None:
        return
    if not isinstance(messages, list):
        yield "« messages » doit être une liste"
        return
    if len(messages) > MESSAGES_MAX:
        yield f"au plus {MESSAGES_MAX} messages"
    vus = set()
    for i, m in enumerate(messages):
        ou = f"message n° {i + 1}"
        if not isinstance(m, dict):
            yield f"{ou} : doit être un objet"
            continue
        code = m.get("code")
        if not isinstance(code, str) or not CODE_MESSAGE.match(code):
            yield f"{ou} : « code » invalide (lettres et chiffres)"
        elif code in vus:
            yield f"{ou} : code {code} en double"
        else:
            vus.add(code)
            ou = code
        categorie = m.get("categorie")
        if categorie not in CATEGORIES:
            yield f"{ou} : « categorie » parmi {sorted(CATEGORIES)}"
            continue
        fixes = CODES_FIXES.get(categorie)
        if fixes is not None and code not in fixes:
            yield f"{ou} : dans « {categorie} », codes possibles {sorted(fixes)}"
        attendues = CATEGORIES[categorie]
        for langue in LANGUES:
            texte = m.get(langue)
            yield from _texte(texte, f"{ou}.{langue}")
            if isinstance(texte, str):
                trouvees = set(VARIABLE.findall(texte))
                if trouvees != attendues:
                    yield (
                        f"{ou}.{langue} : variables {sorted(trouvees)}, "
                        f"attendues {sorted(attendues)}"
                    )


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
    print(
        f"OK : version {contenu['version']}, {len(contenu['rappels'])} rappels, "
        f"{len(contenu.get('messages', []))} messages."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
