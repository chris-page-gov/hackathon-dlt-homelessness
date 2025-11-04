import dlt, pandas as pd, os
from typing import Dict, Any
from src.common.io_utils import yield_local_files, download_bytes, read_any_table, normalise_columns, add_lineage
from src.common.geo_utils import guess_period_from_filename

@dlt.resource(name="ons_pipr_raw", write_disposition="append")
def ons_pipr_raw(files:list[str]|None=None, urls:list[str]|None=None):
    files = files or []
    urls = urls or []
    for f in yield_local_files(files):
        period = guess_period_from_filename(os.path.basename(f))
        tables = read_any_table(f)
        for sheet, df in tables.items():
            yield add_lineage(normalise_columns(df), source=f, table=sheet, period=period)
    for u in urls or []:
        period = guess_period_from_filename(os.path.basename(u))
        content = download_bytes(u)
        tables = read_any_table(content, filename_hint=u)
        for sheet, df in tables.items():
            yield add_lineage(normalise_columns(df), source=u, table=sheet, period=period)

@dlt.resource(name="ons_affordability_raw", write_disposition="append")
def ons_affordability_raw(files:list[str]|None=None, urls:list[str]|None=None):
    files = files or []
    urls = urls or []
    for f in yield_local_files(files):
        period = guess_period_from_filename(os.path.basename(f))
        tables = read_any_table(f)
        for sheet, df in tables.items():
            yield add_lineage(normalise_columns(df), source=f, table=sheet, period=period)
    for u in urls or []:
        period = guess_period_from_filename(os.path.basename(u))
        content = download_bytes(u)
        tables = read_any_table(content, filename_hint=u)
        for sheet, df in tables.items():
            yield add_lineage(normalise_columns(df), source=u, table=sheet, period=period)

def load_ons_rents_affordability(pipeline, cfg:Dict[str,Any]):
    info1 = pipeline.run(ons_pipr_raw(files=cfg.get("pipr_files"), urls=cfg.get("pipr_urls")))
    info2 = pipeline.run(ons_affordability_raw(files=cfg.get("affordability_files"), urls=cfg.get("affordability_urls")))
    return {"pipr": info1, "affordability": info2}
