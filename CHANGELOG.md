# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- CLI to build PowerPoint slides from an MP4 and timestamped CSV (`presentations/slides_from_mp4.py`).
- Documentation updates covering the slide generation workflow and requirements.

### Changed
- Switched devcontainer setup to always use a project-local venv (`.venv`) for Python, even inside the container, to avoid permission issues and ensure reproducible environments.
- Updated documentation in `.github/copilot-instructions.md` to clarify and reinforce venv and `uv` usage best practices for both local and container development.
- Ensured `.devcontainer/devcontainer.json` and related setup scripts match documentation and best practices.

### Fixed
- Resolved permission errors during dependency installation by avoiding global/system Python installs inside the container.
