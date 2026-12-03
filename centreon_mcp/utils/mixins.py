import asyncio
import json
from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any, ClassVar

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
from centreon_mcp.utils.request import request


class BaseMixin:
    model_type: ClassVar[str]
    endpoint: ClassVar[str]


class CreateMixin[Params: BaseParams](BaseMixin):
    """
    Mixin to add to a Centreon Model a creation method via heritage
    """

    full_params_cls: ClassVar[type[Params]]

    @classmethod
    async def create(cls, params: Params) -> bool:
        """
        Create a resource using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        payload = params.model_dump(mode="json", exclude_none=True, exclude={"model_type"})
        await request("POST", cls.endpoint, payload)
        return True


class ReadMixin[View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a get method via heritage
    """

    view_cls: ClassVar[type[View]]

    @classmethod
    async def get(cls, model_id: int) -> View:
        """
        Get a resource using the client's endpoint, parsed into the client's view_cls.
        """
        content = await request("GET", f"{cls.endpoint}/{model_id}")
        return cls.view_cls(**content)


class DeleteMixin(BaseMixin):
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


class UpdateMixin[PartialParams: BaseParams](BaseMixin, ABC):
    """
    Mixin to add to a Centreon Model a update method via heritage
    """

    partial_params_cls: ClassVar[type[PartialParams]]

    @classmethod
    @abstractmethod
    async def update(cls, model_id: int, params: PartialParams) -> bool: ...


class PutMixin[PartialParams: BaseParams, FullParams: BaseParams, View: BaseView](
    UpdateMixin[PartialParams], ReadMixin[View]
):
    """
    Mixin to add to a Centreon client an update method via heritage
    """

    full_params_cls: ClassVar[type[FullParams]]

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
        data = current.model_dump(exclude={"id"}, exclude_none=True)
        data |= params.model_dump(exclude_none=True, exclude={"model_type"})
        return await cls.put(model_id, cls.full_params_cls(**data))


class PatchMixin[PartialParams: BaseParams](UpdateMixin[PartialParams]):
    """
    Mixin to add to a Centreon Model a patch method via heritage
    """

    @classmethod
    async def patch(cls, model_id: int, params: PartialParams) -> bool:
        """
        Patch a resource using the model's endpoint.
        Return True if successful; otherwise, raise an exception.
        """
        payload = params.model_dump(mode="json", exclude_none=True, exclude={"model_type"})
        await request("PATCH", f"{cls.endpoint}/{model_id}", payload)
        return True

    @classmethod
    async def update(cls, model_id: int, params: PartialParams) -> bool:
        """
        Update a resource using PATCH method.
        Return True if successful; otherwise, raise an exception.
        """
        return await cls.patch(model_id, params)


class ListMixin[Filter: BaseFilter, Order: BaseOrder, View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a list method via heritage
    """

    filter_cls: ClassVar[type[Filter]]
    order_cls: ClassVar[type[Order]]
    view_cls: ClassVar[type[View]]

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


class SetMixin[
    Params: BaseModel,
](BaseMixin):
    """
    Mixin to add to a Centreon Model a set method via heritage
    """

    set_endpoint: ClassVar[str]
    params_cls: ClassVar[type[Params]]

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


class CountMixin[Filter: BaseFilter, View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a count method via heritage
    """

    filter_cls: ClassVar[type[Filter]]
    view_cls: ClassVar[type[View]]

    @classmethod
    async def count(cls, filters: Sequence[Filter] | None = None) -> View:
        """
        Count resources by status matching the provided filters using the client's endpoint.
        """
        params = {"search": json.dumps(BaseFilter.join(filters))}
        content = await request("GET", cls.endpoint, params=params)
        return cls.view_cls(**content)


def dispatch(
    models: Sequence[type[BaseMixin]],
    mixins: Sequence[type[BaseMixin]],
) -> dict[type[BaseMixin], list[type[Any]]]:
    """
    For each mixin, list the models inheriting it, directly or not (a PutMixin model belongs to
    UpdateMixin), in the given models order: it becomes the order of the tools' model_type enums.
    Models are typed `type[Any]` so that callers can annotate each list with its own mixin.
    """
    return {mixin: [model for model in models if issubclass(model, mixin)] for mixin in mixins}
