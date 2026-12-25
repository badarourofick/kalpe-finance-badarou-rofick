from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "kalpe_datasets"
REPORT_DIR = ROOT / "docs"


def missing_report(frame: pd.DataFrame) -> dict[str, int]:
    return {str(column): int(count) for column, count in frame.isna().sum().items() if count}


def describe_csv(path: Path) -> dict:
    frame = pd.read_csv(path)
    return {
        "rows": int(len(frame)),
        "columns": list(frame.columns),
        "missing": missing_report(frame),
        "duplicate_rows": int(frame.duplicated().sum()),
    }


def csv_inventory() -> dict:
    return {
        path.name: describe_csv(path)
        for path in sorted(DATA_DIR.glob("*.csv"))
    }


def main() -> None:
    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"Dataset directory not found: {DATA_DIR}. Extract kalpe_datasets.zip locally."
        )

    train = pd.read_csv(DATA_DIR / "transactions_train.csv")
    test = pd.read_csv(DATA_DIR / "transactions_test.csv")
    users = pd.read_csv(DATA_DIR / "utilisateurs.csv")
    categories = pd.read_csv(DATA_DIR / "categories.csv")
    corrections = pd.read_csv(DATA_DIR / "corrections_utilisateurs.csv")
    budgets = pd.read_csv(DATA_DIR / "budgets.csv")

    train_dates = pd.to_datetime(train["date_heure"], errors="coerce")
    test_dates = pd.to_datetime(test["date_heure"], errors="coerce")
    valid_category_codes = set(categories["code"])
    train_users = set(train["user_id"])
    test_users = set(test["user_id"])

    audit = {
        "inventory": csv_inventory(),
        "exports_bruts_count": len(list((DATA_DIR / "exports_bruts").glob("*"))),
        "train": {
            "rows": len(train),
            "unique_transaction_ids": int(train["transaction_id"].nunique()),
            "duplicate_transaction_ids": int(train["transaction_id"].duplicated().sum()),
            "missing": missing_report(train),
            "invalid_dates": int(train_dates.isna().sum()),
            "date_min": train_dates.min().isoformat() if train_dates.notna().any() else None,
            "date_max": train_dates.max().isoformat() if train_dates.notna().any() else None,
            "non_positive_amounts": int((train["montant_fcfa"] <= 0).sum()),
            "unknown_categories": int((~train["categorie"].isin(valid_category_codes)).sum()),
            "missing_categories": int(train["categorie"].isna().sum()),
            "missing_libelles": int(train["libelle"].isna().sum()),
            "unknown_users": int((~train["user_id"].isin(users["user_id"])).sum()),
            "amount_p99": float(train["montant_fcfa"].quantile(0.99)),
            "amount_max": float(train["montant_fcfa"].max()),
        },
        "test": {
            "rows": len(test),
            "unique_transaction_ids": int(test["transaction_id"].nunique()),
            "duplicate_transaction_ids": int(test["transaction_id"].duplicated().sum()),
            "missing": missing_report(test),
            "invalid_dates": int(test_dates.isna().sum()),
            "date_min": test_dates.min().isoformat() if test_dates.notna().any() else None,
            "date_max": test_dates.max().isoformat() if test_dates.notna().any() else None,
            "non_positive_amounts": int((test["montant_fcfa"] <= 0).sum()),
            "unknown_users": int((~test["user_id"].isin(users["user_id"])).sum()),
        },
        "users": {
            "rows": len(users),
            "unique_user_ids": int(users["user_id"].nunique()),
            "missing": missing_report(users),
        },
        "corrections": {
            "rows": len(corrections),
            "missing": missing_report(corrections),
            "duplicate_transaction_user_rows": int(
                corrections.duplicated(["transaction_id", "user_id"]).sum()
            ),
            "unknown_users": int((~corrections["user_id"].isin(users["user_id"])).sum()),
            "unknown_initial_categories": int(
                (~corrections["categorie_initiale"].isin(valid_category_codes)).sum()
            ),
            "unknown_corrected_categories": int(
                (~corrections["categorie_corrigee"].isin(valid_category_codes)).sum()
            ),
        },
        "budgets": {
            "rows": len(budgets),
            "missing": missing_report(budgets),
            "non_positive_plafonds": int(
                (budgets["plafond_mensuel_fcfa"] <= 0).sum()
            ),
            "unknown_users": int((~budgets["user_id"].isin(users["user_id"])).sum()),
            "unknown_categories": int((~budgets["categorie"].isin(valid_category_codes)).sum()),
        },
        "cross_file": {
            "train_unique_users": len(train_users),
            "test_unique_users": len(test_users),
            "train_test_user_overlap": len(train_users & test_users),
            "transaction_id_overlap_train_test": int(
                len(set(train["transaction_id"]) & set(test["transaction_id"]))
            ),
        },
    }

    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "data_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    lines = [
        "# Audit initial des données",
        "",
        "Résumé factuel produit automatiquement à partir des fichiers locaux.",
        "Ce document décrit les observations disponibles ; les anomalies volontaires",
        "doivent encore être qualifiées ligne par ligne avant toute règle de nettoyage.",
        "",
        "## Inventaire",
        "",
        f"- Fichiers CSV: {len(audit['inventory'])}",
        f"- Fichiers bruts dans `exports_bruts/`: {audit['exports_bruts_count']}",
        "",
        "## Transactions",
        "",
        f"- Train: {audit['train']['rows']} lignes, "
        f"{audit['train']['unique_transaction_ids']} identifiants uniques.",
        f"- Test: {audit['test']['rows']} lignes, "
        f"{audit['test']['unique_transaction_ids']} identifiants uniques.",
        f"- Période train: {audit['train']['date_min']} à {audit['train']['date_max']}.",
        f"- Période test: {audit['test']['date_min']} à {audit['test']['date_max']}.",
        f"- Utilisateurs uniques train/test: "
        f"{audit['cross_file']['train_unique_users']}/{audit['cross_file']['test_unique_users']}.",
        f"- Chevauchement d'utilisateurs train/test: "
        f"{audit['cross_file']['train_test_user_overlap']}.",
        "",
        "## Contrôles d'intégrité",
        "",
        f"- Identifiants transaction dupliqués (train): "
        f"{audit['train']['duplicate_transaction_ids']}.",
        f"- Identifiants transaction dupliqués (test): "
        f"{audit['test']['duplicate_transaction_ids']}.",
        f"- Dates invalides (train/test): "
        f"{audit['train']['invalid_dates']}/{audit['test']['invalid_dates']}.",
        f"- Montants non positifs (train/test): "
        f"{audit['train']['non_positive_amounts']}/{audit['test']['non_positive_amounts']}.",
        f"- Catégories inconnues dans le train: {audit['train']['unknown_categories']}.",
        f"- Catégories manquantes dans le train: "
        f"{audit['train']['missing_categories']}; libellés manquants: "
        f"{audit['train']['missing_libelles']}.",
        f"- Utilisateurs inconnus (train/test): "
        f"{audit['train']['unknown_users']}/{audit['test']['unknown_users']}.",
        f"- Chevauchement d'identifiants transaction train/test: "
        f"{audit['cross_file']['transaction_id_overlap_train_test']}.",
        "",
        "## Autres fichiers",
        "",
        f"- Utilisateurs: {audit['users']['rows']} lignes.",
        f"- Corrections: {audit['corrections']['rows']} lignes.",
        f"- Budgets: {audit['budgets']['rows']} lignes.",
        "",
        "## Points à qualifier manuellement",
        "",
        "- Les montants non positifs, dates invalides, catégories/utilisateurs inconnus",
        "  et doublons sont suspects, mais peuvent être légitimes ou relever d'erreurs.",
        "- Les montants extrêmes doivent être comparés aux opérations et types associés",
        "  avant exclusion.",
        "- Les anomalies volontaires du train nécessitent une comptabilisation et une",
        "  justification par règle: corriger, exclure ou conserver.",
        "",
        "## Sortie machine",
        "",
        "Les valeurs détaillées sont disponibles dans `docs/data_audit.json`.",
    ]
    (REPORT_DIR / "data_audit.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
