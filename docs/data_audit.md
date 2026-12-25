# Audit initial des données

Résumé factuel produit automatiquement à partir des fichiers locaux.
Ce document décrit les observations disponibles ; les anomalies volontaires
doivent encore être qualifiées ligne par ligne avant toute règle de nettoyage.

## Inventaire

- Fichiers CSV: 9
- Fichiers bruts dans `exports_bruts/`: 40

## Transactions

- Train: 423495 lignes, 419302 identifiants uniques.
- Test: 64465 lignes, 64465 identifiants uniques.
- Période train: 2024-07-01T06:01:35 à 2026-06-30T23:55:50.
- Période test: 2024-07-01T06:00:11 à 2026-06-30T23:57:14.
- Utilisateurs uniques train/test: 520/80.
- Chevauchement d'utilisateurs train/test: 0.

## Contrôles d'intégrité

- Identifiants transaction dupliqués (train): 4193.
- Identifiants transaction dupliqués (test): 0.
- Dates invalides (train/test): 12688/0.
- Montants non positifs (train/test): 1696/0.
- Catégories inconnues dans le train: 8459.
- Catégories manquantes dans le train: 8459; libellés manquants: 2116.
- Utilisateurs inconnus (train/test): 0/0.
- Chevauchement d'identifiants transaction train/test: 0.

## Autres fichiers

- Utilisateurs: 610 lignes.
- Corrections: 7023 lignes.
- Budgets: 3602 lignes.

## Points à qualifier manuellement

- Les montants non positifs, dates invalides, catégories/utilisateurs inconnus
  et doublons sont suspects, mais peuvent être légitimes ou relever d'erreurs.
- Les montants extrêmes doivent être comparés aux opérations et types associés
  avant exclusion.
- Les anomalies volontaires du train nécessitent une comptabilisation et une
  justification par règle: corriger, exclure ou conserver.

## Sortie machine

Les valeurs détaillées sont disponibles dans `docs/data_audit.json`.
