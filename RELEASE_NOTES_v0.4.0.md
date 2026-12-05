# Release Notes - Version 0.4.0

**Release Date**: 2026-12-05
**Version**: 0.4.0
**Previous Version**: 0.3.1

## Breaking Change: Requires MCP Python SDK 2.x

0.3.1 declared `mcp>=1.1.2` with no upper bound. Since `uv tool install` and `pip install` resolve fresh rather than from `uv.lock`, a new install now picks up mcp 2.3.0, which removed the low-level `Server` decorator API. The server then fails at import:

```
AttributeError: 'Server' object has no attribute 'list_tools'
```

0.4.0 ports the server to the mcp 2.x API and requires `mcp>=2.3.0,<3`. If something else in your environment pins mcp 1.x, stay on 0.3.1 and install it with `mcp<2`.

## Changes

- **Handlers ported to mcp 2.x**: `list_tools` and `call_tool` are now passed to the `Server` constructor (`on_list_tools=`, `on_call_tool=`) using the 2.x `(ctx, params) -> result` signature, and they return complete `ListToolsResult` / `CallToolResult` objects. Tool schemas use the snake_case `input_schema` field.
- **Missing arguments**: mcp 2.x passes a call's absent `arguments` through as `None`; the server treats that as an empty argument set, so a call without a URL still gets `Error: URL is required` instead of failing.
- **Unknown tool names**: rejected with an `INVALID_PARAMS` (-32602) protocol error carrying `Unknown tool: <name>`. Under mcp 2.x a plain exception would reach the client only as an opaque `Internal server error`.
- **Server version**: `serverInfo.version` now reports this package's version. mcp 2.x sends an empty string by default, and under 1.x the field carried the mcp SDK's version rather than this server's.
- **Tests**: added `tests/test_handlers.py`, which covers tool listing, dispatch, missing arguments, unknown tool names, the advertised tools capability, and the reported version.

## Compatibility

- **Python**: 3.10+ (unchanged; matches mcp 2.3.0's floor)
- **MCP SDK**: `mcp>=2.3.0,<3` (was `mcp>=1.1.2`)
- **Dependencies**: `requirements.txt` pins `mcp==2.3.0` and `pydantic==2.14.4`; mcp 2.3.0 requires `pydantic>=2.12.0`, so the previous `pydantic==2.8.2` pin could no longer be installed.

The tool names, input schemas, and response text are unchanged.

## Installation

```bash
pip install youtube-transcript-mcp==0.4.0
```
