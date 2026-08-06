# Release Notes - Version 0.3.1

**Release Date**: 2026-08-06
**Version**: 0.3.1
**Previous Version**: 0.3.0

## Security Fix

### Path Traversal in `extract_video_id`

**Impact**: A crafted URL (e.g. `https://youtu.be/../../../../tmp/pwned`) could cause the temp-transcript-file write in `get_transcript` to land outside the intended temp directory, because the extracted "video ID" was never validated before being used to build a filesystem path.

- **Fix**: Every code path in `extract_video_id` now validates its candidate against the standard 11-character YouTube ID pattern before returning it; anything that doesn't match falls through to the existing `ValueError` used for unparseable URLs.
- **Related fix**: A `/watch` URL missing its `v` query parameter previously returned `None` (violating the function's own `-> str` contract) instead of raising; it now raises `ValueError` like every other invalid-input case.

## Bug Fixes

- **Temp file collision**: `get_transcript`'s temp filename was derived only from the video ID, so two concurrent requests for the same video could overwrite each other's output before either finished reading it. Filenames now include a random suffix.
- **Test suite regression**: fixed two tests in `tests/test_temp_file_output.py` that hardcoded the pre-fix deterministic filename (broken by the collision fix above), and scoped pytest discovery (`testpaths = ["tests"]`) so a bare `pytest` run from the repo root no longer crashes on `src/youtube_transcript_mcp/test_server.py` — a standalone smoke-test script, not a real pytest suite.
- **Missing dev dependency**: `pytest`/`pytest-asyncio` were never declared anywhere (`pyproject.toml` or `requirements.txt`), so following the documented dev setup produced a venv that couldn't run the test suite. Added a `dev` extra; `pip install -e ".[dev]"` now gets you a working test environment.

## Cleanup

- Removed dead imports (`Optional`, and three `youtube_transcript_api` exceptions — `NotTranslatable`, `CookiePathInvalid`, `TranslationLanguageNotAvailable` — that were imported but unreachable, since the code never calls `.translate()`) and two unused pydantic model classes (`TranscriptInfo`, `TranscriptSegment`).
- Fixed `__init__.py`'s `__version__`, which had been stale at `0.1.0` since before the 0.2.0 release.
- Corrected a README bullet describing an output-format feature that predates the 0.3.0 temp-file redesign.
- Removed stale `build/` and `egg-info/` artifacts left over from a previous local build.

## Compatibility

- **Python**: 3.10+ (unchanged)
- **MCP Protocol**: v1.1.2 (unchanged)
- **Dependencies**: runtime deps unchanged; `dev` extra added (`pytest==9.0.1`, `pytest-asyncio==1.3.0`)

No response-format or tool-schema changes. The only externally-visible behavior difference from 0.3.0: malformed or malicious URLs that previously produced undefined behavior (a silent `None` video ID, or a path-traversal write) now raise a clear `ValueError` instead.

## Installation

```bash
pip install youtube-transcript-mcp==0.3.1
```
