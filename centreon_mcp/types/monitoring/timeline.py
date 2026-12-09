import json
from collections.abc import Sequence
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseView, Page, PageMetadata, Status
from centreon_mcp.utils.request import request

TimelineEventType = Literal["event", "notification", "downtime", "acknowledgement", "comment"]


class TimelineOrder(BaseOrder):
    model_type: Literal["timeline"] = "timeline"

    field: Literal["date", "type", "content"] = "date"
    order: Literal["ASC", "DESC"] = "DESC"


class TimelineFilter(BaseFilter):
    model_type: Literal["timeline"] = "timeline"

    event_type: TimelineEventType | None = Field(
        default=None,
        serialization_alias="type $eq",
        description=(
            "Restrict to a single event type (event, notification, downtime, "
            "acknowledgement, comment)."
        ),
    )
    start_date: datetime | None = Field(
        default=None,
        serialization_alias="date $ge",
        description="Only return events whose date is greater than or equal to this ISO8601 datetime.",
    )
    end_date: datetime | None = Field(
        default=None,
        serialization_alias="date $le",
        description="Only return events whose date is less than or equal to this ISO8601 datetime.",
    )


class TimelineContact(BaseModel):
    id: int | None = None
    name: str | None = None


class TimelineEventView(BaseView):
    id: int
    type: TimelineEventType
    date: datetime
    start_date: datetime | None = None
    end_date: datetime | None = None
    content: str
    contact: TimelineContact | None = None
    status: Status | None = None
    tries: int | None = None


class TimelineEvent:
    """
    Client of the Centreon host and service timeline endpoints.
    """

    @classmethod
    async def _list(
        cls,
        endpoint: str,
        filters: Sequence[TimelineFilter] | None = None,
        limit: int | None = None,
        page: int | None = None,
        order: TimelineOrder | None = None,
    ) -> Page[TimelineEventView]:
        """
        Internal method to list timeline events for a resource.
        """
        search = json.dumps(TimelineFilter.join(filters))
        sort_by = order.sort_by() if order else None
        params = {"search": search, "limit": limit, "page": page, "sort_by": sort_by}
        content = await request("GET", endpoint, params=params)
        return Page(
            results=[TimelineEventView(**item) for item in content["result"]],
            meta=PageMetadata(**content["meta"]),
        )

    @classmethod
    async def list_for_host(
        cls,
        host_id: int,
        filters: Sequence[TimelineFilter] | None = None,
        limit: int | None = None,
        page: int | None = None,
        order: TimelineOrder | None = None,
    ) -> Page[TimelineEventView]:
        """
        List timeline events for a host.
        """
        endpoint = f"api/latest/monitoring/hosts/{host_id}/timeline"
        return await cls._list(endpoint, filters, limit, page, order)

    @classmethod
    async def list_for_service(
        cls,
        host_id: int,
        service_id: int,
        filters: Sequence[TimelineFilter] | None = None,
        limit: int | None = None,
        page: int | None = None,
        order: TimelineOrder | None = None,
    ) -> Page[TimelineEventView]:
        """
        List timeline events for a service.
        """
        endpoint = f"api/latest/monitoring/hosts/{host_id}/services/{service_id}/timeline"
        return await cls._list(endpoint, filters, limit, page, order)
