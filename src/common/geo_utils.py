import re, pandas as pd

def coerce_la_code(series: pd.Series)->pd.Series:
    """Try to coerce local authority code columns to GSS codes (E06, E07, E08, E09, etc.)."""
    def f(x):
        if x is None:
            return None
        s = str(x).strip().upper()
        m = re.match(r"^[EWSN]\d{{8}}$", s)  # GSS code like E09000033
        return s if m else None
    return series.map(f)

def guess_period_from_filename(name:str)->str|None:
    """Heuristic: pull YYYYQ[1-4] or YYYY or YYYY-MM from filenames."""
    import re
    s = name.lower()
    m = re.search(r"(20\d{2})[_-]?(q[1-4])", s)
    if m:
        return f"{m.group(1)}{m.group(2).upper()}"
    m = re.search(r"(20\d{2})[-_](\d{2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    m = re.search(r"(20\d{2})", s)
    if m:
        return m.group(1)
    return None
