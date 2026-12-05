# ABOUTME: Tests for the MCP protocol handlers (tool listing and dispatch).
# ABOUTME: Exercises the mcp 2.x (ctx, params) -> result handler contract.

from unittest.mock import patch

import pytest
from mcp import MCPError
from mcp.types import (
    INVALID_PARAMS,
    CallToolRequestParams,
    CallToolResult,
    ListToolsResult,
)

from youtube_transcript_mcp.server import (
    handle_call_tool,
    handle_list_tools,
    server,
)


@pytest.mark.asyncio
async def test_list_tools_returns_both_tools():
    result = await handle_list_tools(None, None)

    assert isinstance(result, ListToolsResult)
    names = {tool.name for tool in result.tools}
    assert names == {"get_transcript", "list_transcripts"}
    for tool in result.tools:
        assert tool.input_schema["required"] == ["url"]


@pytest.mark.asyncio
async def test_call_tool_dispatches_to_get_transcript():
    with patch("youtube_transcript_mcp.server.get_transcript") as mock_get:
        mock_get.return_value = []
        params = CallToolRequestParams(name="get_transcript", arguments={"url": "abc"})

        result = await handle_call_tool(None, params)

    assert isinstance(result, CallToolResult)
    mock_get.assert_called_once_with({"url": "abc"})


@pytest.mark.asyncio
async def test_call_tool_with_no_arguments_reports_missing_url():
    params = CallToolRequestParams(name="list_transcripts", arguments=None)

    result = await handle_call_tool(None, params)

    assert result.content[0].text == "Error: URL is required"


@pytest.mark.asyncio
async def test_call_tool_unknown_name_is_invalid_params():
    params = CallToolRequestParams(name="no_such_tool", arguments={})

    with pytest.raises(MCPError) as excinfo:
        await handle_call_tool(None, params)

    assert excinfo.value.error.code == INVALID_PARAMS


def test_server_advertises_tools_capability():
    options = server.create_initialization_options()

    assert options.capabilities.tools is not None


def test_server_reports_package_version():
    from youtube_transcript_mcp import __version__

    options = server.create_initialization_options()

    assert options.server_version == __version__
