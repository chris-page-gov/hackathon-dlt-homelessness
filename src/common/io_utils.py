import io, os, glob, requests
import pandas as pd

def yield_local_files(patterns:list[str]):
    for pat in patterns or []:
        for path in glob.glob(pat):
            yield path

def download_bytes(url:str)->bytes:
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    return resp.content

def read_any_table(path_or_bytes, filename_hint:str|None=None)->dict[str, pd.DataFrame]:
    """
    Returns a dict of {sheet_or_table_name: DataFrame}
    - Supports: .xlsx, .xls, .ods, .csv
    """
    if isinstance(path_or_bytes, (bytes, bytearray)):
        bio = io.BytesIO(path_or_bytes)
        hint = (filename_hint or "").lower()
        if hint.endswith(".csv"):
            return {"table": pd.read_csv(bio)}
        if hint.endswith(".ods"):
            return pd.read_excel(bio, sheet_name=None, engine="odf")
        # default excel
        return pd.read_excel(bio, sheet_name=None)
    else:
        path = path_or_bytes
        low = path.lower()
        if low.endswith(".csv"):
            return {"table": pd.read_csv(path)}
        if low.endswith(".ods"):
            return pd.read_excel(path, sheet_name=None, engine="odf")
        return pd.read_excel(path, sheet_name=None)

def normalise_columns(df: pd.DataFrame)->pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns]
    return df

def add_lineage(df: pd.DataFrame, source: str, table: str, period: str|None=None)->pd.DataFrame:
    out = df.copy()
    out["__source"] = source
    out["__table"] = table
    if period is not None:
        out["period"] = period
    return out
