import asyncio
import json
from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel

from centreon_mcp.utils.base import (
    BaseFilter,
    BaseOrder,
    BaseParams,
    BaseResource,
    BaseView,
    Page,
    PageMetadata,
)
from centreon_mcp.utils.mixins.base import (
    BaseCountMixin,
    BaseCreateMixin,
    BaseDeleteMixin,
    BaseListMixin,
    BasePatchMixin,
    BasePutMixin,
    BaseReadMixin,
    BaseSetMixin,
)
from centreon_mcp.utils.request import request


class CreateMixin[Params: BaseParams](BaseCreateMixin[Params]):
    """
    Mixin to add to a Centreon Model a creation method via heritage
    """

    @classmethod
    async def create(cls, params: Params) -> bool:
        """
        Create a resource using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        payload = params.model_dump(mode="json", exclude_none=True, exclude={"model_type"})
        await request("POST", cls.endpoint, payload)
        return True


class ReadMixin[View: BaseView](BaseReadMixin[View]):
    """
    Mixin to add to a Centreon client a get method via heritage
    """

    @classmethod
    async def get(cls, model_id: int) -> View:
        """
        Get a resource using the client's endpoint, parsed into the client's view_cls.
        """
        content = await request("GET", f"{cls.endpoint}/{model_id}")
        return cls.view_cls(**content)


class DeleteMixin(BaseDeleteMixin):
    """
    Mixin to add to a Centreon Model a delete method via heritage
    """

    @classmethod
    async def _delete(cls, model_id: int) -> bool:
        """
        Delete a resource using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        await request("DELETE", f"{cls.endpoint}/{model_id}")
        return True

    @classmethod
    async def delete(cls, model_ids: list[int]) -> dict[int, bool | BaseException]:
        """
        Delete multiple resources concurrently by their ids.
        Return a dict mapping each id to True on success, or to the raised
        exception on failure; never raises for individual deletion errors.
        """
        tasks = [asyncio.create_task(cls._delete(model_id)) for model_id in model_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return dict(zip(model_ids, results, strict=True))


class PutMixin[PartialParams: BaseParams, FullParams: BaseParams, View: BaseView](
    BasePutMixin[PartialParams, FullParams, View], ReadMixin[View]
):
    """
    Mixin to add to a Centreon client an update method via heritage
    """

    @classmethod
    async def put(cls, model_id: int, params: FullParams) -> bool:
        """
        Put a resource using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        payload = params.model_dump(mode="json", exclude_none=True, exclude={"model_type"})
        await request("PUT", f"{cls.endpoint}/{model_id}", payload)
        return True

    @classmethod
    async def update(cls, model_id: int, params: PartialParams) -> bool:
        """
        Update a resource by fetching its current state, merging the partial params over it, and sending the result via PUT.
        Return True if successful; otherwise, raise an exception.
        """
        current = await cls.get(model_id)
        data = current.model_dump(include=set(cls.full_params_cls.model_fields), exclude_none=True)
        data |= params.model_dump(exclude_none=True, exclude={"model_type"})
        return await cls.put(model_id, cls.full_params_cls(**data))


class PatchMixin[PartialParams: BaseParams](BasePatchMixin[PartialParams]):
    """
    Mixin to add to a Centreon Model a patch method via heritage
    """

    patch_content_type = "application/json"


class ListMixin[Filter: BaseFilter, Order: BaseOrder, View: BaseView](
    BaseListMixin[Filter, Order, View]
):
    """
    Mixin to add to a Centreon client a list method via heritage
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
        List resources matching the provided filters, pagination and order using the client's endpoint.
        """
        extras = extras or {}
        search = json.dumps(BaseFilter.join(filters))
        sort_by = order.sort_by() if order else None
        params = {"search": search, "limit": limit, "page": page, "sort_by": sort_by, **extras}
        content = await request("GET", cls.endpoint, params=params)
        return Page(
            results=[cls.view_cls(**item) for item in content["result"]],
            meta=PageMetadata(**content["meta"]),
        )


class SetMixin[Params: BaseModel](BaseSetMixin[Params]):
    """
    Mixin to add to a Centreon Model a set method via heritage
    """

    @classmethod
    async def set(cls, params: Params, resources: list[BaseResource]) -> bool:
        """
        Set an action on resources using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        payload = {
            cls.model_type: params.model_dump(
                mode="json", exclude_none=True, exclude={"model_type"}
            ),
            "resources": [resource.dump() for resource in resources],
        }
        await request("POST", cls.set_endpoint, payload)
        return True


class CountMixin[Filter: BaseFilter, View: BaseView](BaseCountMixin[Filter, View]):
    """
    Mixin to add to a Centreon client a count method via heritage
    """

    @classmethod
    async def count(cls, filters: Sequence[Filter] | None = None) -> View:
        """
        Count resources by status matching the provided filters using the client's endpoint.
        """
        params = {"search": json.dumps(BaseFilter.join(filters))}
        content = await request("GET", cls.endpoint, params=params)
        return cls.view_cls(**content)
