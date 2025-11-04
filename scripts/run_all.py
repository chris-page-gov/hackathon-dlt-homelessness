#!/usr/bin/env python3
import argparse, os, sys, yaml
from dotenv import load_dotenv

import dlt

# Pipelines
from pipelines.dluhc_homelessness.pipeline import load_dluhc_homelessness
from pipelines.dluhc_rough_sleeping.pipeline import load_rough_sleeping_snapshot
from pipelines.gla_chain_london.pipeline import load_chain_annual
from pipelines.ons_rents_affordability.pipeline import load_ons_rents_affordability
from pipelines.moj_possessions.pipeline import load_moj_possessions
from pipelines.dwp_statxplore.pipeline import load_statxplore_minimal

def make_pipeline(destination:str, dataset:str, db_url:str|None=None):
    kwargs = {"pipeline_name": "homelessness_pilot", "dataset_name": dataset, "destination": destination}
    if destination == "postgres" and db_url:
        kwargs["dataset_name"] = dataset
        os.environ["DLT_DATA_WRITER__CREDENTIALS"] = db_url  # dlt picks env for postgres
    if destination == "duckdb":
        # dlt will create duckdb file in working dir; use env to set path if needed
        pass
    return dlt.pipeline(**kwargs)

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Run all dlt pipelines for homelessness pilot")
    parser.add_argument("--destination", default=os.getenv("DESTINATION", "duckdb"), choices=["duckdb","postgres"])
    parser.add_argument("--dataset", default=os.getenv("DATASET", "homelessness"))
    parser.add_argument("--db-url", default=os.getenv("DB_URL"))
    parser.add_argument("--config", default="config/datasets.yaml")
    parser.add_argument("--statx", action="store_true", help="Run optional Stat-Xplore extracts")
    args = parser.parse_args()

    with open(args.config, "r") as f:
        cfg = yaml.safe_load(f)

    pipe = make_pipeline(args.destination, args.dataset, args.db_url)

    print(">> Loading DLUHC homelessness (Detailed LA)...")
    info1 = load_dluhc_homelessness(pipe, cfg.get("dluhc_homelessness", {}))
    print(info1)

    print(">> Loading DLUHC Rough Sleeping snapshot...")
    info2 = load_rough_sleeping_snapshot(pipe, cfg.get("dluhc_rough_sleeping", {}))
    print(info2)

    print(">> Loading CHAIN (London) annual tables...")
    info3 = load_chain_annual(pipe, cfg.get("gla_chain_london", {}))
    print(info3)

    print(">> Loading ONS rents & affordability...")
    info4 = load_ons_rents_affordability(pipe, cfg.get("ons_rents_affordability", {}))
    print(info4)

    print(">> Loading MoJ possessions...")
    info5 = load_moj_possessions(pipe, cfg.get("moj_possessions", {}))
    print(info5)

    if args.statx:
        print(">> Loading DWP Stat-Xplore (minimal)...")
        info6 = load_statxplore_minimal(pipe, cfg.get("dwp_statxplore", {}))
        print(info6)

    print("All loads complete.")

if __name__ == "__main__":
    main()
