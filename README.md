# Homelessness & Rough Sleeping — dlt Pilot (UK)

**Purpose (facts).** This repo is a minimal, reproducible ingestion stack to explore UK homelessness and rough sleeping using open official statistics, built on [dlt (data load tool)](https://github.com/dlt-hub/dlt). It targets a hackathon-style workflow: fetch raw releases, normalise into a warehouse (DuckDB/Postgres), and compute simple, comparable indicators across local authorities (LAs).

**Datasets covered (fact):**

- **DLUHC Statutory Homelessness (England)** — Detailed LA tables (temporary accommodation, duties, reasons for loss of last home).
- **DLUHC Rough Sleeping Snapshot (England)** — Autumn single-night counts (by LA).
- **GLA / CHAIN (London)** — Annual/quarterly rough-sleeping tables (flows, demographics, outcomes) — London only.
- **ONS** — Price Index of Private Rents (PIPR, monthly) and House price to workplace-based earnings **affordability ratio** (annual).
- **MoJ** — Landlord & mortgage possession statistics (pressure indicator).
- **DWP Stat‑Xplore (optional)** — Housing Benefit and UC with Housing Element (API with disclosure control).

> ⚠️ **Methodology caveats (facts):** Rough-sleeping “snapshot” is a single-night count with method variation across LAs; it does **not** equal total homelessness. CHAIN is London-only and not generalisable to the rest of England. Stat‑Xplore extracts are subject to suppression and rate-limiting.

---

## Quick start

### 0) Prerequisites

- [Docker](https://docs.docker.com/get-docker/) installed (for devcontainer support)
- VS Code with [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

### 1) Open in Dev Container

1. Open this folder in VS Code.
2. When prompted, "Reopen in Container" (or use the Command Palette: `Dev Containers: Reopen in Container`).
3. The container will build automatically and install all dependencies from `requirements.txt` using Python 3.10.

### 2) Configure

Copy and edit the examples:

```bash
cp .env.example .env
cp config/datasets.example.yaml config/datasets.yaml
```

- **`.env`**: destination and credentials (e.g. Postgres URL, Stat‑Xplore token).
- **`config/datasets.yaml`**: filepaths or URLs for the latest official releases.

### 3) Run

```bash
# Ingest everything into DuckDB (default path: ./homelessness.duckdb)
python scripts/run_all.py --destination duckdb --dataset homelessness

# or into Postgres
python scripts/run_all.py --destination postgres --dataset homelessness --db-url postgresql://user:pass@host:5432/dbname
```

### 4) Explore

- Open the DuckDB file in **DuckDB CLI** or **DBeaver**.
- Start with the views in `scripts/make_views.sql` to compute per‑capita indicators.

---

## Presentation tooling

Use the slide generator to turn a timestamped CSV and MP4 into a PowerPoint deck.

```bash
python presentations/slides_from_mp4.py presentations/assets/Hacking_Homelessness.mp4 presentations/slides.csv presentations/assets/Hacking_Homelessness.pptx
```

**Requirements**
- `ffmpeg`/`ffprobe` available on your PATH.
- CSV columns: `slide`, `timestamp` (`MM:SS` or `HH:MM:SS`), `notes`, optional `title`.
- Output `.pptx` is written to the path you provide; extracted frames are temporary and cleaned up automatically.

See `presentations/slides-from-mp4.md` for the full specification.

---

## Repo layout

```text
src/
  common/                 # helpers (downloader, parsing, geography)
  pipelines/
    dluhc_homelessness/   # Detailed LA tables (Excel/ODS)
    dluhc_rough_sleeping/ # Annual snapshot (ODS)
    gla_chain_london/     # CHAIN annual tables (ODS)
    ons_rents_affordability/ # PIPR & affordability (Excel/CSV)
    moj_possessions/      # Possession stats (CSV/ODS)
    dwp_statxplore/       # Optional: REST API client
scripts/
  run_all.py              # Orchestrates dlt pipelines
  make_views.sql          # Example analytics views (rates per population/households)
config/
  datasets.yaml           # RELEASE URLS / local file paths (you maintain)
data/
  raw/                    # Place manual downloads here when needed
  staging/                # Staged files (auto)
```

---

## Opinions (to help you evaluate)

- **Why dlt?** Python-first, low lock‑in, rapid custom connectors (good for one-off APIs and mixed formats common in UK stats).
- **Trade‑off:** You own ops and data quality normalisation vs. plug‑and‑play SaaS ELT. This skeleton keeps transforms light to stay hack‑friendly.

---

## Licence

MIT — see `LICENSE`.
