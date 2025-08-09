"""
fastmcp_xls_server.py

A tiny helper that turns functions defined in `xls.py` into MCP tools on a
FastMCP server. Any public function in `xls.py` (or a subset you select) will
be exposed as a tool with a JSON-schema derived from its type hints.

Usage
-----
from fastmcp_xls_server import get_tool_server

server = await get_tool_server(enabled_tools=["sum_column", "list_sheets"])
# Mount into your hub or hand a Client(server) to your agent framework.

Assumptions
-----------
- There is an `xls.py` in your PYTHONPATH with at least one function.
- Each function has sensible Python type hints for parameters (return type is optional).
- Tools are synchronous or async; sync functions are run in a thread executor.

Optional function metadata
--------------------------
If a function in `xls.py` defines:
  __mcp_name__ = "custom-name"
  __mcp_description__ = "human-friendly description"
those will be used for the tool name/description instead of defaults.
"""
from __future__ import annotations

import asyncio
import inspect
import uuid
from typing import Any, Callable, Dict, Optional, Type, get_type_hints

from pydantic import BaseModel, create_model

try:
    # Your functions live here
    import xls  # noqa: F401  (required alongside this file)
except Exception as e:  # pragma: no cover - hard failure helps during setup
    raise ImportError("Expected an 'xls.py' module alongside this file.") from e

try:
    from fastmcp import FastMCP, Context
except Exception as e:  # pragma: no cover
    raise ImportError(
        "fastmcp is required. Install with `pip install fastmcp`."
    ) from e


def _build_params_model(func: Callable[..., Any]) -> Type[BaseModel]:
    """
    Build a Pydantic model from a callable's signature for MCP args schema.
    - Ignores *args/**kwargs parameters.
    - Parameters without annotations default to 'Any'.
    - Default values are propagated where present.
    """
    sig = inspect.signature(func)
    hints = get_type_hints(func, include_extras=True)
    fields: Dict[str, tuple[type[Any], Any]] = {}

    for name, param in sig.parameters.items():
        if param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
            # Not representable in JSON schema. Skip.
            continue

        ann: type[Any] = hints.get(name, Any)
        if param.default is inspect._empty:
            fields[name] = (ann, ...)
        else:
            fields[name] = (ann, param.default)

    # If there are no params, create an empty model
    if not fields:
        return create_model(f"{func.__name__}_Params")  # type: ignore[return-value]

    return create_model(f"{func.__name__}_Params", **fields)  # type: ignore[return-value]


def _discover_functions(module, allow: Optional[list[str]]) -> Dict[str, Callable[..., Any]]:
    """
    Return public callables from a module, optionally filtering by 'allow'.
    Skips dunder/private names and non-callables.
    """
    funcs: Dict[str, Callable[..., Any]] = {}
    for name in dir(module):
        if name.startswith("_"):
            continue
        if allow and name not in allow:
            continue
        obj = getattr(module, name)
        if callable(obj):
            funcs[name] = obj
    return funcs


def _tool_name(func: Callable[..., Any], fallback: str) -> str:
    return getattr(func, "__mcp_name__", fallback)


def _tool_description(func: Callable[..., Any]) -> str:
    return getattr(func, "__mcp_description__", inspect.getdoc(func) or f"MCP tool for '{func.__name__}' from xls.py")


def _register_function_as_tool(server: FastMCP[Context], func: Callable[..., Any]) -> None:
    """
    Wrap a plain Python function as a FastMCP tool.
    The generated tool is named after func.__mcp_name__ or func.__name__.
    Parameters are described by a Pydantic model derived from the function signature.
    """
    params_model = _build_params_model(func)
    name = _tool_name(func, func.__name__)
    description = _tool_description(func)

    @server.tool(name=name, description=description)
    async def _wrapped(params: params_model, ctx: Context) -> Any:  # type: ignore[name-defined]
        # Convert Pydantic model to kwargs for the underlying function
        kwargs = params.model_dump()

        try:
            await ctx.info(f"[xls] Calling {func.__name__}")
        except Exception:
            # Context may not always be provided by the caller; ignore ctx logging errors.
            pass

        try:
            if inspect.iscoroutinefunction(func):
                result = await func(**kwargs)  # type: ignore[misc]
            else:
                loop = asyncio.get_running_loop()
                result = await loop.run_in_executor(None, lambda: func(**kwargs))  # type: ignore[misc]
        except Exception as e:
            try:
                await ctx.error(f"[xls] {func.__name__} failed: {e!r}")
            except Exception:
                pass
            # Reraise to surface tool failure to the agent framework
            raise

        try:
            await ctx.info(f"[xls] {func.__name__} finished")
        except Exception:
            pass

        # FastMCP will JSON-encode common Python types (dict/list/str/number/bool/None)
        return result


async def get_tool_server(
    company_id: Optional[uuid.UUID] = None,
    enabled_tools: Optional[list[str]] = None,
    server_name: str = "XLS Tools",
) -> FastMCP[Context]:
    """
    Build and return a FastMCP server that exposes functions from `xls.py` as tools.

    Args:
        company_id: Optional tenant identifier; not used directly here but kept
                    for parity with other server factories and future logging/ACLs.
        enabled_tools: If provided, only these function names from `xls.py` are exposed.
        server_name: Name for the MCP server.

    Returns:
        FastMCP[Context]: an in-process MCP server ready to be mounted or given to a Client.
    """
    server: FastMCP[Context] = FastMCP(server_name)

    selected = _discover_functions(xls, enabled_tools)
    if not selected:
        raise RuntimeError(
            "No functions discovered in xls.py. "
            "Ensure xls.py exists and includes at least one public function, "
            "or pass enabled_tools with valid function names."
        )

    # Register each discovered function as a tool
    for fn in selected.values():
        _register_function_as_tool(server, fn)

    # Optionally, you could add a trivial 'ping' tool for quick connectivity checks
    @server.tool(name="ping", description="Health check: returns 'pong'.")
    async def _ping(_: BaseModel, __: Context) -> str:  # params unused
        return "pong"

    return server


# Optional: convenient alias that matches your phrasing ("get_tool_server")
# while also allowing a more specific name later without breaking imports.
get_xls_tools_mcp_server = get_tool_server
