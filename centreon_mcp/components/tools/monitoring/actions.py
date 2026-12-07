from collections.abc import Sequence
from typing import Annotated, cast

from fastmcp import FastMCP
from pydantic import Field

from centreon_mcp import logger
from centreon_mcp.auth import Role, require_roles
from centreon_mcp.types.monitoring.actions import (
    MODELS_MIXIN_DELETE,
    MODELS_MIXIN_LIST,
    MODELS_MIXIN_SET,
    MonitoringAction,
    MonitoringActionDeleteModelType,
    MonitoringActionFilter,
    MonitoringActionListModelType,
    MonitoringActionOrder,
    MonitoringActionParams,
    MonitoringActionSetModelType,
)
from centreon_mcp.utils.base import FILTERS_FIELD, BaseResource, Page

actions = FastMCP()


@actions.tool(
    annotations={
        "title": "List monitoring actions",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.READER),
    tags={"25.10", "26.10"},
)
async def list_monitoring_actions(
    model_type: MonitoringActionListModelType,
    filters: Annotated[Sequence[MonitoringActionFilter] | None, FILTERS_FIELD] = None,
    limit: Annotated[int, Field(ge=1)] = 50,
    page: Annotated[int, Field(ge=1)] = 1,
    order: MonitoringActionOrder | None = None,
) -> Page[MonitoringAction]:
    """
    List real-time monitoring actions matching the given filters.
    The action kind is selected via model_type:
        - Acknowledgements
        - Downtimes
    If no filters are provided, ask users to provide at least one filter,
    unless retrieving all entities is explicitly intended.
    """
    logger.info("Executing tool list_monitoring_actions")

    # Check compatibility between model and order types
    if order is not None:
        order.check(model_type)

    # Check compatibility between model and filters types
    if filters is not None:
        [f.check(model_type) for f in filters]

    result = await MODELS_MIXIN_LIST[model_type].list(filters, limit, page, order)
    return cast(Page[MonitoringAction], result)


@actions.tool(
    annotations={
        "title": "Set monitoring actions",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.EDITOR),
    tags={"25.10", "26.10"},
)
async def set_monitoring_actions(
    model_type: MonitoringActionSetModelType,
    params: MonitoringActionParams,
    resources: list[BaseResource],
) -> bool:
    """
    Set a real-time monitoring actions on selected resources.
    The action kind is selected via model_type:
        - Acknowledgement
        - Downtime
        - Check
        - Comment
    """
    logger.info("Executing tool set_monitoring_actions")

    # Check compatibility between model and params types
    params.check(model_type)

    return await MODELS_MIXIN_SET[model_type].set(params, resources)


@actions.tool(
    annotations={
        "title": "Cancel monitoring actions",
        "readOnlyHint": False,
        "destructiveHint": True,
        "idempotentHint": False,
        "openWorldHint": True,
    },
    auth=require_roles(Role.EDITOR),
    tags={"25.10", "26.10"},
)
async def cancel_monitoring_actions(
    model_type: MonitoringActionDeleteModelType,
    model_ids: list[int],
) -> dict[int, bool | BaseException]:
    """
    Cancel real-time monitoring actions  from their ids.
    The action kind is selected via model_type:
        - Acknowledgement
        - Downtime
    """
    logger.info("Executing tool cancel_monitoring_actions")
    return await MODELS_MIXIN_DELETE[model_type].delete(model_ids)
