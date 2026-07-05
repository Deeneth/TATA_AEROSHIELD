"""Loads and converts raw CMAPSS txt files into processed CSVs with RUL labels."""

import os

import pandas as pd

COLUMNS = [
    "unit", "cycle", "op1", "op2", "op3",
    "T2", "T24", "T30", "T50",
    "P2", "P15", "P30",
    "Nf", "Nc", "epr", "Ps30", "phi",
    "NRf", "NRc", "BPR", "farB", "htBleed",
    "Nf_dmd", "PCNfR_dmd", "W31", "W32"
]


def load_train(filepath) -> pd.DataFrame:
    df = pd.read_csv(filepath, sep=r"\s+", header=None, names=COLUMNS, engine="python")
    df = df.dropna(axis=1, how="all")
    df["RUL"] = df.groupby("unit")["cycle"].transform("max") - df["cycle"]
    return df


def load_test(test_filepath, rul_filepath) -> pd.DataFrame:
    df = pd.read_csv(test_filepath, sep=r"\s+", header=None, names=COLUMNS, engine="python")
    df = df.dropna(axis=1, how="all")

    rul_last = pd.read_csv(rul_filepath, sep=r"\s+", header=None, names=["RUL_last"], engine="python")

    last_cycles = df.groupby("unit")["cycle"].transform("max")
    # unit IDs are 1-indexed; align to rul_last using unit - 1 as the index
    rul_at_last = df["unit"].map(lambda u: rul_last.loc[u - 1, "RUL_last"])
    df["RUL"] = rul_at_last + (last_cycles - df["cycle"])
    return df


def convert_all(raw_folder, processed_folder):
    os.makedirs(processed_folder, exist_ok=True)

    for subset in ["FD001", "FD002", "FD003", "FD004"]:
        train_df = load_train(os.path.join(raw_folder, f"train_{subset}.txt"))
        train_out = os.path.join(processed_folder, f"train_{subset}.csv")
        try:
            train_df.to_csv(train_out, index=False)
            print(f"{subset} train: {len(train_df)} rows saved to {train_out}")
        except PermissionError:
            print(f"[SKIP] {train_out} is locked by another process. Close it and re-run.")
            continue

        test_df = load_test(
            os.path.join(raw_folder, f"test_{subset}.txt"),
            os.path.join(raw_folder, f"RUL_{subset}.txt")
        )
        test_out = os.path.join(processed_folder, f"test_{subset}.csv")
        try:
            test_df.to_csv(test_out, index=False)
            print(f"{subset} test:  {len(test_df)} rows saved to {test_out}")
        except PermissionError:
            print(f"[SKIP] {test_out} is locked by another process. Close it and re-run.")

    print("All files converted successfully")


if __name__ == "__main__":
    convert_all(
        raw_folder="data/raw",
        processed_folder="data/processed"
    )
