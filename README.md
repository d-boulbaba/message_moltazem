# message_moltazem

Messages (versets, hadiths, phrases d'encouragement) de l'application
**Moltazem**. L'application télécharge `messages.json` une fois par jour et
garde une copie sur le téléphone : modifier ce fichier change les messages
sans publier de nouvelle version de l'application.

## ⚠️ Avant de publier

- **Chaque texte religieux doit être vérifié** (texte arabe, traduction,
  référence) par une personne compétente. Mettre alors `"verifie": true`.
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
      "prieres": null,
      "verifie": true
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
| `verifie` | `true` une fois le texte vérifié. |

## Modifier depuis le téléphone ou le navigateur

Sur GitHub : ouvrir `messages.json` → icône crayon → modifier → *Commit
changes*. Vérifier ensuite la coche verte dans l'onglet *Actions*.

La liste de départ (29 rappels) reprend celle intégrée à l'application
(`lib/data/contenu/rappels.dart` du dépôt `moltazem`), encore à vérifier.
