from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "id",
    "categoria",
    "codigo_alarme",
    "mensagem",
    "descricao",
    "causa_provavel",
    "solucao",
    "capitulo_manual",
]


def load_alarm_data(csv_path: str | Path) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo CSV nao encontrado: {path}")

    dataframe = pd.read_csv(path)
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in dataframe.columns]
    if missing_columns:
        raise ValueError(f"Colunas obrigatorias ausentes no CSV: {missing_columns}")

    dataframe = dataframe.fillna("")
    return dataframe


def load_authorized_objects(csv_path: str | Path) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo de objetos autorizados nao encontrado: {path}")

    dataframe = pd.read_csv(path).fillna("")
    expected = {"object_id", "descricao", "status"}
    missing_columns = sorted(expected.difference(dataframe.columns))
    if missing_columns:
        raise ValueError(f"Colunas obrigatorias ausentes no CSV de objetos: {missing_columns}")
    return dataframe
