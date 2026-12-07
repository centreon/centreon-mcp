import json
from collections.abc import Sequence
from typing import Annotated, cast

from fastmcp import FastMCP
from pydantic import Field

from centreon_mcp import logger
from centreon_mcp.auth import Role, require_roles
from centreon_mcp.components.tools.monitoring.actions import actions
from centreon_mcp.types.monitoring import (
    MODELS_MIXIN_LIST,
    Monitoring,
    MonitoringFilter,
    MonitoringListModelType,
    MonitoringOrder,
)
from centreon_mcp.types.monitoring.resource import (
    Resource,
    ResourceFilter,
    ResourceOrder,
    ResourceView,
)
from centreon_mcp.types.monitoring.status import (
    MODELS_MIXIN_COUNT,
    ResourceStatusCount,
    ResourceStatusCountFilter,
    ResourceStatusCountModelType,
)
from centreon_mcp.utils.base import (
    FILTERS_FIELD,
    Page,
    ResourceStatus,
    ResourceType,
    StatusType,
)

monitoring = FastMCP()
monitoring.mount(actions)


@monitoring.tool(
    annotations={
        "title": "List resources (hosts and services) in real-time monitoring",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def list_monitoring_resources(
    filters: Annotated[list[ResourceFilter] | None, FILTERS_FIELD] = None,
    types: list[ResourceType] | None = None,
    statuses: list[ResourceStatus] | None = None,
    hostgroup_names: list[str] | None = None,
    servicegroup_names: list[str] | None = None,
    host_category_names: list[str] | None = None,
    service_category_names: list[str] | None = None,
    monitoring_server_names: list[str] | None = None,
    status_types: list[StatusType] | None = None,
    limit: Annotated[int, Field(ge=1)] = 50,
    page: Annotated[int, Field(ge=1)] = 1,
    order: ResourceOrder | None = None,
) -> Page[ResourceView]:
    """
    List resources (hosts and services) in real-time monitoring matching the given filters.
    If no filters are provided, ask users to provide at least one filter,
    unless retrieving all resources is explicitly intended.
    """
    logger.info("Executing tool list_monitoring_resources")
    fields = {
        "types": types,
        "statuses": statuses,
        "hostgroup_names": hostgroup_names,
        "servicegroup_names": servicegroup_names,
        "host_category_names": host_category_names,
        "service_category_names": service_category_names,
        "monitoring_server_names": monitoring_server_names,
        "status_types": status_types,
    }
    extras = {name: json.dumps(value) for name, value in fields.items() if value}
    return await Resource.list(filters, limit, page, order, extras)


@monitoring.tool(
    annotations={
        "title": "List monitoring entities",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def list_monitoring_entities(
    model_type: MonitoringListModelType,
    filters: Annotated[Sequence[MonitoringFilter] | None, FILTERS_FIELD] = None,
    limit: Annotated[int, Field(ge=1)] = 50,
    page: Annotated[int, Field(ge=1)] = 1,
    order: MonitoringOrder | None = None,
) -> Page[Monitoring]:
    """
    List real-time monitoring entities matching the given filters.
    The entities kind is selected via model_type:
        - Host Groups
        - Service Groups
        - Monitoring Servers
    If no filters are provided, ask users to provide at least one filter,
    unless retrieving all entities is explicitly intended.
    """
    logger.info("Executing tool list_monitoring")

    # Check compatibility between model and order types
    if order is not None:
        order.check(model_type)

    # Check compatibility between model and filters types
    if filters is not None:
        [f.check(model_type) for f in filters]

    result = await MODELS_MIXIN_LIST[model_type].list(filters, limit, page, order)
    return cast(Page[Monitoring], result)


@monitoring.tool(
    annotations={
        "title": "Count resources by status in real-time monitoring",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def count_monitoring_resources_by_status(
    model_type: ResourceStatusCountModelType,
    filters: Annotated[Sequence[ResourceStatusCountFilter] | None, FILTERS_FIELD] = None,
) -> ResourceStatusCount:
    """
    Count resources (host/service) by status in real-time monitoring matching given filters.
    If no filters are provided, ask users to provide at least one filter,
    unless counting all resources statuses is explicitly intended.
    Use this tool instead of list_monitoring_resources when only aggregate counts are needed.
    """
    logger.info("Executing tool count_monitoring_resources_by_status")

    # Check compatibility between model and filters types
    if filters is not None:
        [f.check(model_type) for f in filters]

    count = await MODELS_MIXIN_COUNT[model_type].count(filters)
    return cast(ResourceStatusCount, count)
