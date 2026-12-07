from typing import Annotated

from fastmcp import FastMCP
from pydantic import Field

from centreon_mcp import logger
from centreon_mcp.auth import Role, require_roles
from centreon_mcp.types.monitoring.timeline import (
    TimelineEvent,
    TimelineEventView,
    TimelineFilter,
    TimelineOrder,
)
from centreon_mcp.utils.base import FILTERS_FIELD, Page

timeline = FastMCP()


@timeline.tool(
    annotations={
        "title": "Get the event timeline of a host in real-time monitoring",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def get_host_timeline(
    host_id: int,
    filters: Annotated[list[TimelineFilter] | None, FILTERS_FIELD] = None,
    limit: Annotated[int, Field(ge=1)] = 50,
    page: Annotated[int, Field(ge=1)] = 1,
    order: TimelineOrder | None = None,
) -> Page[TimelineEventView]:
    """
    Get the event timeline of a single host in real-time monitoring.
    Events include state changes, notifications, downtimes, acknowledgements and comments,
    each with a timestamp and content. Useful to answer "what happened recently on this
    resource ?" without leaving the conversation.
    Use tool `list_monitoring_resources` first to get the host_id
    """
    logger.info("Executing tool get_host_timeline")
    return await TimelineEvent.list_for_host(
        host_id, filters=filters, limit=limit, page=page, order=order
    )


@timeline.tool(
    annotations={
        "title": "Get the event timeline of a service in real-time monitoring",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def get_service_timeline(
    host_id: int,
    service_id: int,
    filters: Annotated[list[TimelineFilter] | None, FILTERS_FIELD] = None,
    limit: Annotated[int, Field(ge=1)] = 50,
    page: Annotated[int, Field(ge=1)] = 1,
    order: TimelineOrder | None = None,
) -> Page[TimelineEventView]:
    """
    Get the event timeline of a single service in real-time monitoring.
    Events include state changes, notifications, downtimes, acknowledgements and comments,
    each with a timestamp and content. Useful to answer "what happened recently on this
    resource ?" without leaving the conversation.
    Use tool `list_monitoring_resources` first to get the host_id and service_id.
    """
    logger.info("Executing tool get_service_timeline")
    return await TimelineEvent.list_for_service(
        host_id, service_id, filters=filters, limit=limit, page=page, order=order
    )
