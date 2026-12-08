import asyncio
import json
from contextlib import asynccontextmanager
from typing import get_args

from fastmcp import FastMCP
from httpx import AsyncClient
from mcp.types import Icon
from starlette.requests import Request
from starlette.responses import JSONResponse

from centreon_mcp import Settings, auth, logger, settings
from centreon_mcp.components import components
from centreon_mcp.types.platform import Platform
from centreon_mcp.utils import request


@asynccontextmanager
async def lifespan(app: FastMCP):
    """
    Lifespan context manager for FastMCP application.
    """

    # Log global and authentication settings
    logger.info("Global Settings: %s", settings.model_dump_json(indent=2))
    logger.info("Authentication Settings: %s", auth.plugin.settings.model_dump_json(indent=2))

    # Initialize Centreon client
    request.client = AsyncClient(verify=settings.verify, timeout=settings.client_timeout)

    try:
        # Test Centreon API connectivity and get web version
        tenants = await auth.plugin.tenants()
        tasks = [asyncio.create_task(Platform.get_web_version(tenant)) for tenant in tenants]
        versions = await asyncio.gather(*tasks)

        # Warn, without refusing to start, when a tenant runs another API version than the
        # configured one: most of the API is unchanged across versions, so a mismatch is more
        # likely to break a few calls than all of them. Tenants resolved per request, outside
        # plugin.tenants(), cannot be checked here.
        mismatches = [
            f"{tenant.name} ({tenant.base_url}): {version.version}"
            for tenant, version in zip(tenants, versions)
            if not version.version.startswith(f"{settings.api_version}.")
        ]
        if mismatches:
            logger.warning(
                "CENTREON_API_VERSION is %s, but these tenants run another Centreon Web API "
                "version: %s",
                settings.api_version,
                ", ".join(mismatches),
            )

        logger.info(
            "Connected Tenants: %s",
            json.dumps(
                [
                    {"name": tenant.name, "url": tenant.base_url, "version": version.version}
                    for tenant, version in zip(tenants, versions)
                ],
                indent=2,
            ),
        )

        yield

    finally:
        # Close Centreon Client, also when startup fails
        await request.client.aclose()


mcp = FastMCP(
    name="Centreon MCP Server",
    lifespan=lifespan,
    website_url=settings.mcp_website_url,
    icons=[Icon(src=settings.mcp_icon_url)] if settings.mcp_icon_url else None,
)


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    """
    Report that the process is up, for the probes of an orchestrator.

    It deliberately says nothing about Centreon: a platform being unreachable is not a reason to
    restart the server or to take it out of the load balancer, since the other tenants it serves
    are unaffected.
    """
    return JSONResponse({"status": "ok"})


def main():

    # Set log level from environment variable
    logger.setLevel(settings.mcp_log_level)

    # Load auth plugin
    auth.load()

    # Attach auth plugin provider to mcp server
    mcp.auth = auth.plugin.provider()

    # Import built in and plugin specific components
    [mcp.mount(server) for server in [*components, *auth.plugin.components()]]

    # Hide the components tagged only with other Centreon API versions: untagged ones support every
    # version, and enabling the configured version keeps those tagged with several
    api_versions = set(get_args(Settings.model_fields["api_version"].annotation))
    mcp.disable(tags=api_versions - {settings.api_version})
    mcp.enable(tags={settings.api_version})

    # Start Centreon MCP
    mcp.run(transport="http", host=settings.mcp_host, port=settings.mcp_port)


if __name__ == "__main__":
    main()
