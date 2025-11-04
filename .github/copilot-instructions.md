## Commit Message Best Practices

- Use [Conventional Commits](https://www.conventionalcommits.org/) to clearly indicate the type of change in each commit message.
- Start commit messages with a type, such as:
  - `feat:` for new features
  - `fix:` for bug fixes
  - `docs:` for documentation changes
  - `chore:` for maintenance or tooling
  - `refactor:` for code changes that neither fix a bug nor add a feature
  - `test:` for adding or updating tests
- Example: `feat: add devcontainer for reproducible setup`
- Use the imperative mood and keep the first line concise (ideally under 50 characters).
## Markdown Editing Best Practices

- When editing markdown files (README, CHANGELOG, etc.), always follow markdown linting best practices to avoid common errors (e.g., MD032, MD022, MD031, MD040).
- Ensure lists and headings are surrounded by blank lines.
- Always specify a language for fenced code blocks (e.g., ```bash, ```python, ```text).
- Surround fenced code blocks with blank lines.
- Use proper heading levels and do not skip levels.
- When in doubt, refer to the [Markdownlint rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md).

## Changelog and Documentation Best Practices

- All notable changes must be recorded in `CHANGELOG.md` following the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.
- For every code, config, or data structure change, update relevant documentation files (e.g., `README.md`, `copilot-instructions.md`, example configs) to reflect the new behavior or usage.
- When adding new features, document usage and configuration in the README and provide example YAML if relevant.
- When making breaking changes, clearly mark them in the changelog and update all affected documentation sections.
- Ensure docstrings and comments are kept in sync with code changes, especially for data columns/types and pipeline usage.
# Copilot Instructions for AI Coding Agents

## Project Overview
- **Purpose:** Ingest, normalize, and analyze UK homelessness and rough sleeping statistics using [dlt](https://github.com/dlt-hub/dlt) pipelines. Data is loaded from official sources (Excel, ODS, CSV, API) into DuckDB or Postgres for analysis.
- **Major Components:**
  - `src/common/`: Shared utilities for file I/O, downloading, parsing, and geography.
  - `src/pipelines/`: One subfolder per dataset; each has a `pipeline.py` with a dlt resource and a `load_*` function.
  - `scripts/run_all.py`: Orchestrates all pipelines, reading config from `config/datasets.yaml`.
  - `config/datasets.yaml`: User-maintained list of file globs/URLs for each dataset.
  - `data/raw/`: Place for manual downloads if not using URLs.

## Key Workflows
- **Install:** Use Python 3.10+. **Always create and use a project-local venv (e.g. `.venv`) inside the repo root to avoid permission issues.**
- **Package management:** Use [uv](https://github.com/astral-sh/uv) for all dependency installs and upgrades. Do not use system Python or global pip installs.

  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install -U pip uv
  uv pip install -r requirements.txt
  ```

  If `uv` is not available, fall back to `pip install -r requirements.txt` **inside the venv**.
# Copilot Instructions for AI Coding Agents

## Devcontainer & Python Environment Best Practices

- **Always use a project-local venv (`.venv`) inside the repo root when working in the devcontainer.**
- **Never install Python packages globally or outside the venv.**
- **Always use `uv` for dependency management inside the venv.**
- The devcontainer is configured to activate `.venv` and install all dependencies with `uv` on creation. If you change dependencies, update `requirements.txt` and re-run the install commands above inside the venv.
- This avoids all known permission issues and ensures reproducible, isolated environments for all contributors and AI agents.
- **Configure:** Copy `.env.example` to `.env` and `config/datasets.example.yaml` to `config/datasets.yaml`. Edit as needed.
- **Run All Pipelines:**
  ```bash
  python scripts/run_all.py --destination duckdb --dataset homelessness
  # or for Postgres:
  python scripts/run_all.py --destination postgres --dataset homelessness --db-url postgresql://user:pass@host:5432/dbname
  ```
- **Explore Data:**
  - Open the DuckDB file or connect to Postgres.
  - Use example views in `scripts/make_views.sql` for analytics.

## Project Conventions
- **Pipelines:** Each dataset has a dedicated pipeline module. All pipelines use dlt resources and yield normalized DataFrames with lineage columns (`__source`, `__table`, `period`).
- **File Patterns:** File globs and URLs are configured in YAML; pipelines expect lists of files/URLs.
- **Column Normalization:** All columns are lowercased, spaces/hyphens replaced with underscores.
- **Lineage:** Each row is tagged with source, table, and period for traceability.
- **No heavy transforms:** Pipelines focus on light normalization, not complex ETL.

## Integration & Dependencies
- **dlt** for pipeline orchestration and data loading.
- **pandas** for all data manipulation.
- **requests** for HTTP downloads.
- **openpyxl/odfpy** for Excel/ODS parsing.
- **python-dotenv** for environment variable management.

## Examples & Patterns
- See `src/common/io_utils.py` for file reading and normalization logic.
- See `src/pipelines/*/pipeline.py` for dlt resource and loader patterns.
- Example config: `config/datasets.example.yaml`.

## Tips for AI Agents
- Always update `config/datasets.yaml` when adding new data sources.
- When adding a new pipeline, follow the structure in existing `pipeline.py` files.
- Use the `add_lineage` and `normalise_columns` helpers for all ingested tables.
- Keep transforms minimal and reproducible; avoid dataset-specific hacks in shared code.

## Type Hints and Data Documentation

- Use Python type hints for function arguments and return values where possible, but do not enforce strict types on dataframes or dicts representing raw/unknown data.
- For dataframes or dicts from external/unknown sources, use `pd.DataFrame`, `dict[str, Any]`, or `Any` as appropriate.
- **Always document the expected columns and types for any dataframe or dict returned/yielded by a function in the function's docstring or as a comment above the relevant code.**
- Avoid strict static type checking (e.g., `mypy --strict`) on pipeline code that ingests arbitrary data.
- Use docstrings to clarify the structure and meaning of data, especially when the schema is not fixed.

---
For more, see `README.md` and comments in each pipeline module.
