# message_moltazem

Tous les messages de l'application **Moltazem** : versets, hadiths,
encouragements affichés dans l'application et textes des notifications.
L'application télécharge `messages.json` une fois par jour et
garde une copie sur le téléphone : modifier ce fichier change les messages
sans publier de nouvelle version de l'application.

## ⚠️ Avant de publier

- **Ne publier que des textes vérifiés** (texte arabe, traduction,
  référence) : l'application les utilise tels quels, dès le lendemain.
- Ce dépôt doit rester modifiable **par toi seul** : ce qui est publié ici
  arrive directement sur le téléphone de tous les utilisateurs.
- Augmenter `"version"` de 1 à chaque modification.
- Vérifier le fichier : `python outils/valider.py messages.json` (GitHub le
  fait aussi à chaque envoi : onglet *Actions*, coche verte = OK).

## Format

```json
{
  "format": 1,
  "version": 2,
  "rappels": [
    {
      "code": "V1",
      "ar": "إِنَّ الصَّلَاةَ كَانَتْ عَلَى الْمُؤْمِنِينَ كِتَابًا مَّوْقُوتًا",
      "fr": "La prière est prescrite aux croyants à des heures déterminées.",
      "en": "Prayer is prescribed for the believers at fixed times.",
      "source": {
        "ar": "سورة النساء، الآية 103",
        "fr": "Coran, An-Nisa 4:103",
        "en": "Quran, An-Nisa 4:103"
      },
      "usages": ["notifEntree"],
      "prieres": null
    }
  ]
}
```

| Champ | Rôle |
|---|---|
| `code` | Repère unique et stable : `V` verset, `H` hadith, `P` propre à une prière, `S` phrase simple, suivi d'un numéro (`V12`). Ne jamais réutiliser un code supprimé. |
| `ar`, `fr`, `en` | Le texte dans chaque langue (400 caractères au plus, ni lien ni balise). |
| `source` | Référence dans les trois langues, ou `null` pour une phrase simple. |
| `usages` | Où le message apparaît : `notifEntree` (notification « C'est l'heure de… » et relances), `notifManquee` (prière manquée), `carteDuJour` (carte « Rappel du jour » de l'accueil). |
| `prieres` | `null` : toutes les prières ; sinon une liste parmi `Fajr`, `Dhuhr`, `Asr`, `Maghrib`, `Isha`. |

## Section `messages` : encouragements et notifications

```json
{
  "code": "notifRelance2",
  "categorie": "notifRelance",
  "ar": "قم إلى صلاة {priere}، ففيها راحة القلب وطمأنينته.",
  "fr": "Levez-vous pour {priere} : la prière apaise le cœur.",
  "en": "Rise for {priere}: prayer brings peace to the heart."
}
```

Les mots entre accolades sont remplacés par l'application. Un texte doit
employer **toutes** les variables de sa catégorie, et aucune autre :

| Catégorie | Où | Variables |
|---|---|---|
| `confirmation` | Après « J'ai prié » | — |
| `priereManquee` | Une prière vient d'être manquée | — |
| `objectifAtteint` | Les 5 prières du jour faites | — |
| `nouveauRecord` | Nouveau record de série | `{duree}` (« 9 jours ») |
| `serieEnCours` | Série en cours | `{duree}` |
| `retourApresPause` | Retour après des jours d'absence | — |
| `notifRelance` | Relance de notification | `{priere}` |
| `notifRelanceDerniere` | Relance de la dernière prière du jour | `{priere}` |
| `notifRelanceParfaite` | Relance quand la journée est parfaite jusque-là | `{priere}` |
| `notifRelanceSerie` | Relance quand une série est en cours | `{duree}`, `{priere}` |
| `notifManquee` | Encouragement à rattraper une prière | `{priere}` |
| `notifManqueeSerie` | Idem, avec une série en cours | `{duree}`, `{priere}` |
| `notifVendredi` | Rappel du vendredi (titre, texte, hadith) | — |
| `notifBilan` | Bilan de la semaine (parfait, pareil, moins) | — |
| `notifJeune` | Veille d'un jour de jeûne, de Ramadan | — |

Ajouter un message : une nouvelle entrée avec un code inédit et une
catégorie existante ; l'application les fait tourner (un par jour, ou par
notification). Exception : dans `notifVendredi`, `notifBilan` et
`notifJeune`, chaque code a un rôle fixe (titre, texte…) : on peut en
modifier le texte, pas en ajouter. Le validateur refuse une variable
manquante ou inconnue.

## Section `adhkar` : adhkar après la prière, du matin et du soir

```json
{
  "code": "A3",
  "titre": { "ar": "التسبيح", "fr": "Le tasbih", "en": "Tasbih" },
  "ar": "سُبْحَانَ اللَّهِ",
  "fr": "Gloire à Allah.",
  "en": "Glory be to Allah.",
  "repetitions": 33,
  "moments": ["apresPriere"],
  "prieres": null,
  "source": { "ar": "رواه مسلم", "fr": "Muslim", "en": "Muslim" }
}
```

| Champ | Rôle |
|---|---|
| `code` | Repère unique parmi les adhkar : `A` après la prière, `M` matin (ou matin et soir), `S` soir seulement, suivi d'un numéro. |
| `titre` | Titre affiché en haut de la carte, dans les trois langues (ex. « Ayat al-Koursi », « Sayyid al-Istighfar »), ou `null`. |
| `ar`, `fr`, `en` | Texte arabe et son sens (1500 caractères au plus). |
| `repetitions` | Nombre de fois (1 à 1000) : le compteur de l'écran part de là. |
| `moments` | Un ou plusieurs parmi `apresPriere`, `matin`, `soir`. |
| `prieres` | Après la prière seulement : `null` = après toutes, sinon la liste (ex. `["Fajr", "Maghrib"]` pour les mu'awwidhat × 3). |
| `source` | Référence dans les trois langues, ou `null`. |
| `fadl` | Bienfait promis à qui le dit (hadith et sa référence), dans les trois langues, ou `null`. Affiché sous le texte. |

L'ordre du fichier est l'ordre d'affichage. Si la section est absente ou
vide, l'application garde ses adhkar intégrés.

## Ce que fait l'application

- Une fois par jour, elle télécharge `messages.json` et regarde `version`.
- Version plus grande que la sienne, et fichier valide : la liste du
  fichier **remplace** l'ancienne (un message supprimé ici disparaît).
- Même version, fichier invalide ou pas d'internet : rien ne change.
- Une catégorie absente ou vide : l'application utilise ses messages
  intégrés pour cette catégorie (de même pour `adhkar`).
- Les notifications déjà programmées gardent leur texte jusqu'à la
  prochaine ouverture de l'application.

## Modifier depuis le téléphone ou le navigateur

Sur GitHub : ouvrir `messages.json` → icône crayon → modifier → *Commit
changes*. Vérifier ensuite la coche verte dans l'onglet *Actions*.

La liste de départ (29 rappels, 35 messages) reprend celle intégrée à
l'application (`tool/exporter_messages.dart` du dépôt `moltazem`), encore à
vérifier.
