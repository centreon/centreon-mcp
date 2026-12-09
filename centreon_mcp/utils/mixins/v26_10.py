from collections.abc import Sequence
from typing import Any

from centreon_mcp.utils.base import (
    BaseFilter,
    BaseOrder,
    BaseParams,
    BaseView,
    Page,
    PageMetadata,
)
from centreon_mcp.utils.mixins.base import BaseListMixin, BasePatchMixin

# Unchanged from 25.10
from centreon_mcp.utils.mixins.v25_10 import (
    CountMixin,
    CreateMixin,
    DeleteMixin,
    PutMixin,
    ReadMixin,
    SetMixin,
)
from centreon_mcp.utils.request import request

__all__ = [
    "CountMixin",
    "CreateMixin",
    "DeleteMixin",
    "ListMixin",
    "PatchMixin",
    "PutMixin",
    "ReadMixin",
    "SetMixin",
]


class ListMixin[Filter: BaseFilter, Order: BaseOrder, View: BaseView](
    BaseListMixin[Filter, Order, View]
):
    """
    Mixin to add to a Centreon client a list method on an API Platform endpoint, which takes the
    conditions of a filter as query parameters (its fields' serialization aliases): it can
    neither combine several filters with OR nor sort.
    """

    @classmethod
    async def list(
        cls,
        filters: Sequence[Filter] | None = None,
        limit: int | None = None,
        page: int | None = None,
        order: Order | None = None,
        extras: dict[str, Any] | None = None,
    ) -> Page[View]:
        """
        List resources matching the filter, pagination and extra query parameters.
        Raise ValueError for several filters or an order, before any request.
        """
        if filters is not None and len(filters) > 1:
            raise ValueError(
                f"model_type {cls.model_type!r} accepts a single filter on this Centreon API version"
            )
        if order is not None:
            raise ValueError(
                f"model_type {cls.model_type!r} cannot be sorted on this Centreon API version"
            )
        params = (
            filters[0].model_dump(by_alias=True, exclude_none=True, exclude={"model_type"})
            if filters
            else {}
        )
        params |= {"page": page, "itemsPerPage": limit, **(extras or {})}
        # Only JSON-LD carries the total count, as `totalItems` next to the `member` items
        content = await request("GET", cls.endpoint, params=params, accept="application/ld+json")
        return Page(
            results=[cls.view_cls(**item) for item in content["member"]],
            meta=PageMetadata(page=page or 1, limit=limit or 30, total=content["totalItems"]),
        )


class PatchMixin[PartialParams: BaseParams](BasePatchMixin[PartialParams]):
    """
    Mixin to add to a Centreon client a patch method on an API Platform endpoint, which takes a
    merge-patch body: a key left out stays untouched.
    """

    patch_content_type = "application/merge-patch+json"
