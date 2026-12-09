from unittest.mock import AsyncMock, patch

from centreon_mcp.types.monitoring.timeline import (
    TimelineEvent,
    TimelineEventView,
    TimelineFilter,
    TimelineOrder,
)
from centreon_mcp.utils.base import Page, PageMetadata

MODULE = "centreon_mcp.types.monitoring.timeline"


@patch(f"{MODULE}.request", new_callable=AsyncMock)
async def test_timeline_list_for_host(request: AsyncMock):

    # Setup args
    host_id = 10
    filters = [TimelineFilter(event_type="downtime")]
    limit = 50
    page = 1
    order = TimelineOrder(field="type", order="ASC")

    # Mock request
    event = {"id": 1, "type": "downtime", "date": "2026-05-28T10:00:00Z", "content": "content"}
    request.return_value = {"result": [event], "meta": {"page": page, "limit": limit, "total": 1}}

    # Call test function
    result = await TimelineEvent.list_for_host(host_id, filters, limit, page, order)

    # Assert request called with right args
    params = {
        "search": '{"$or": [{"$and": [{"type": {"$eq": "downtime"}}]}]}',
        "limit": limit,
        "page": page,
        "sort_by": '{"type": "ASC"}',
    }
    request.assert_awaited_once_with(
        "GET", f"api/latest/monitoring/hosts/{host_id}/timeline", params=params
    )

    # Assert results
    assert result == Page(
        results=[TimelineEventView.model_validate(event)],
        meta=PageMetadata(page=page, limit=limit, total=1),
    )


@patch(f"{MODULE}.request", new_callable=AsyncMock)
async def test_timeline_list_for_service(request: AsyncMock):

    # Setup args
    host_id = 10
    service_id = 10
    filters = [TimelineFilter(event_type="downtime")]
    limit = 50
    page = 1
    order = TimelineOrder(field="type", order="ASC")

    # Mock request
    request.return_value = {"result": [], "meta": {"page": page, "limit": limit, "total": 0}}

    # Call test function
    result = await TimelineEvent.list_for_service(host_id, service_id, filters, limit, page, order)

    # Assert request called with right args
    params = {
        "search": '{"$or": [{"$and": [{"type": {"$eq": "downtime"}}]}]}',
        "limit": limit,
        "page": page,
        "sort_by": '{"type": "ASC"}',
    }
    request.assert_awaited_once_with(
        "GET",
        f"api/latest/monitoring/hosts/{host_id}/services/{service_id}/timeline",
        params=params,
    )

    # Assert results
    assert result == Page(results=[], meta=PageMetadata(page=page, limit=limit, total=0))
