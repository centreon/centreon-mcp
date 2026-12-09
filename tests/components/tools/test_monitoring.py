import json
from typing import Literal
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from centreon_mcp.components.tools.monitoring import (
    count_monitoring_resources_by_status,
    list_monitoring_entities,
    list_monitoring_resources,
)
from centreon_mcp.types.monitoring.resource import ResourceFilter, ResourceOrder

MODULE = "centreon_mcp.components.tools.monitoring"


@patch(f"{MODULE}.Resource.list", new_callable=AsyncMock)
@patch(f"{MODULE}.logger", new_callable=MagicMock)
async def test_list_monitoring_resources(logger: MagicMock, list_mixin: AsyncMock):

    # Setup args
    filters = [ResourceFilter.model_construct()]
    limit = 50
    page = 1
    order = ResourceOrder()
    hostgroup_names = ["hostgroup_name_10"]
    monitoring_server_names = ["monitoring_server_name_10"]

    # Mock logger
    logger.info.return_value = None

    # Mock Resource.list
    resources = MagicMock()
    list_mixin.return_value = resources

    # Call test function
    results = await list_monitoring_resources(
        filters,
        limit=limit,
        page=page,
        order=order,
        hostgroup_names=hostgroup_names,
        monitoring_server_names=monitoring_server_names,
    )

    # Assert Resource.list called with right args
    fields = {
        "hostgroup_names": hostgroup_names,
        "monitoring_server_names": monitoring_server_names,
    }
    extras = {name: json.dumps(value) for name, value in fields.items() if value}
    list_mixin.assert_awaited_once_with(filters, limit, page, order, extras)

    # Assert result
    assert results == resources


@pytest.mark.parametrize(
    "model_type",
    [
        "host_group",
        "service_group",
        "monitoring_server",
    ],
)
@patch("centreon_mcp.utils.mixins.v25_10.ListMixin.list", new_callable=AsyncMock)
@patch(f"{MODULE}.logger", new_callable=MagicMock)
async def test_list_monitoring_entities(
    logger: MagicMock,
    list_mixin: AsyncMock,
    model_type: Literal[
        "host_group",
        "service_group",
        "monitoring_server",
    ],
):

    # Setup args
    filters = [MagicMock()]
    limit = 50
    page = 1
    order = MagicMock()

    # Mock logger
    logger.debug.return_value = None

    models = MagicMock()
    list_mixin.return_value = models

    # Call test function
    results = await list_monitoring_entities(model_type, filters, limit, page, order)

    # Assert ListMixin.list called with right args
    list_mixin.assert_awaited_once_with(filters, limit, page, order)

    # Assert result
    assert results == models


@pytest.mark.parametrize(
    "model_type",
    ["host", "service"],
)
@patch("centreon_mcp.utils.mixins.v25_10.CountMixin.count", new_callable=AsyncMock)
@patch(f"{MODULE}.logger", new_callable=MagicMock)
async def test_count_monitoring_resource_by_status(
    logger: MagicMock,
    count_mixin: AsyncMock,
    model_type: Literal["host", "service"],
):

    # Setup args
    filters = [MagicMock()]

    # Mock logger
    logger.debug.return_value = None

    # Mock CountMixin.count
    count = MagicMock()
    count_mixin.return_value = count

    # Call test function
    result = await count_monitoring_resources_by_status(model_type, filters)

    # Assert CountMixin.count called with correct args
    count_mixin.assert_awaited_once_with(filters)

    # Assert result
    assert result == count
