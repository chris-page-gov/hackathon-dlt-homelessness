import os, time, json, requests, dlt
from typing import Dict, Any

STATX_API = "https://stat-xplore.dwp.gov.uk/webapi/rest/v1/"

def _auth_headers():
    tok = os.getenv("STATX_TOKEN")
    if not tok:
        raise RuntimeError("STATX_TOKEN not set in environment.")
    return {"Authorization": f"Bearer {tok}", "Content-Type":"application/json"}

def _table_request(dataset:str, area:str)->dict:
    # Minimal example body; you will likely refine this for specific measures.
    return {
        "database":"{}{}".format(dataset, ""),
        "measures":["Value"],
        "dimensions":[
            {"id":"Geography", "options":[area]}
        ],
        "recodes":{},
        "filterType":"Standard"
    }

@dlt.resource(name="statx_minimal", write_disposition="append")
def statx_minimal(dataset:str, geography:str):
    # Discover available areas is more involved; for demo we assume geography already a valid code/group.
    body = _table_request(dataset, geography)
    r = requests.post(STATX_API + "table", headers=_auth_headers(), data=json.dumps(body), timeout=120)
    r.raise_for_status()
    yield {"dataset": dataset, "geography": geography, "payload": r.json()}

def load_statxplore_minimal(pipeline, cfg:Dict[str,Any]):
    hb = cfg.get("hb_dataset", "housing_benefit")
    uc = cfg.get("uc_he_dataset", "uc_housing_element")
    geo = cfg.get("geography", "LA")
    info1 = pipeline.run(statx_minimal(hb, geo))
    info2 = pipeline.run(statx_minimal(uc, geo))
    return {"hb": info1, "uc_he": info2}
