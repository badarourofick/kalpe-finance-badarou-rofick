# Kalpé Finance

Application web multi-utilisateurs pour l'import, la catégorisation, l'apprentissage des corrections et la prévision du budget.

## Documents fournis

- Cahier des charges
- Archive `kalpe_datasets.zip`

## Données

Les données fournies sont synthétiques. L'archive de données ne doit pas être publiée dans le dépôt.

Le fichier `transactions_train.csv` doit être placé hors du dépôt ou ignoré par Git. Aucun mot de passe, jeton ou relevé réel ne doit être versionné.

Pour travailler localement, extraire `kalpe_datasets.zip` à la racine du dépôt :

```text
kalpe_datasets/
```

Ce dossier est ignoré par Git. Pour reproduire l'audit initial :

```bash
python -m pip install pandas
python ml/audit_datasets.py
```

Le rapport généré se trouve dans `docs/data_audit.md` et les valeurs détaillées
dans `docs/data_audit.json`.

## Utilisation déclarée de l'IA

Les outils d'IA peuvent être utilisés pour assister l'analyse, le code,
la documentation et les tests. Toute partie générée doit être relue, comprise
et vérifiable par l'étudiant avant la soutenance.

## Développement

Les instructions d'installation détaillées seront ajoutées avec l'application.
