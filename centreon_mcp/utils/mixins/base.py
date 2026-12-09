from abc import abstractmethod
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
)
from centreon_mcp.utils.request import request


class BaseMixin:
    model_type: ClassVar[str]
    endpoint: ClassVar[str]


class BaseCreateMixin[Params: BaseParams](BaseMixin):
    """
    Mixin to add to a Centreon client a creation method via heritage
    """

    full_params_cls: ClassVar[type[Params]]

    @classmethod
    @abstractmethod
    async def create(cls, params: Params) -> bool: ...


class BaseReadMixin[View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a get method via heritage
    """

    view_cls: ClassVar[type[View]]

    @classmethod
    @abstractmethod
    async def get(cls, model_id: int) -> View: ...


class BaseDeleteMixin(BaseMixin):
    """
    Mixin to add to a Centreon client a bulk delete method via heritage
    """

    @classmethod
    @abstractmethod
    async def delete(cls, model_ids: list[int]) -> dict[int, bool | BaseException]: ...


class BaseUpdateMixin[PartialParams: BaseParams](BaseMixin):
    """
    Mixin to add to a Centreon client an update method via heritage
    """

    partial_params_cls: ClassVar[type[PartialParams]]

    @classmethod
    @abstractmethod
    async def update(cls, model_id: int, params: PartialParams) -> bool: ...


class BasePutMixin[PartialParams: BaseParams, FullParams: BaseParams, View: BaseView](
    BaseUpdateMixin[PartialParams], BaseReadMixin[View]
):
    """
    Mixin to add to a Centreon client an update method through PUT via heritage
    """

    full_params_cls: ClassVar[type[FullParams]]

    @classmethod
    @abstractmethod
    async def put(cls, model_id: int, params: FullParams) -> bool: ...


class BasePatchMixin[PartialParams: BaseParams](BaseUpdateMixin[PartialParams]):
    """
    Mixin to add to a Centreon client an update method through PATCH via heritage
    """

    patch_content_type: ClassVar[str]

    @classmethod
    async def patch(cls, model_id: int, params: PartialParams) -> bool:
        """
        Patch a resource using the model's endpoint, with the body media type of its API version.
        Return True if successful; otherwise, raise an exception.
        """
        payload = params.model_dump(mode="json", exclude_none=True, exclude={"model_type"})
        await request(
            "PATCH", f"{cls.endpoint}/{model_id}", payload, content_type=cls.patch_content_type
        )
        return True

    @classmethod
    async def update(cls, model_id: int, params: PartialParams) -> bool:
        """
        Update a resource using PATCH method.
        Return True if successful; otherwise, raise an exception.
        """
        return await cls.patch(model_id, params)


class BaseListMixin[Filter: BaseFilter, Order: BaseOrder, View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a list method via heritage
    """

    filter_cls: ClassVar[type[Filter]]
    order_cls: ClassVar[type[Order]]
    view_cls: ClassVar[type[View]]

    @classmethod
    @abstractmethod
    async def list(
        cls,
        filters: Sequence[Filter] | None = None,
        limit: int | None = None,
        page: int | None = None,
        order: Order | None = None,
        extras: dict[str, Any] | None = None,
    ) -> Page[View]: ...


class BaseSetMixin[Params: BaseModel](BaseMixin):
    """
    Mixin to add to a Centreon client a set method via heritage
    """

    set_endpoint: ClassVar[str]
    params_cls: ClassVar[type[Params]]

    @classmethod
    @abstractmethod
    async def set(cls, params: Params, resources: list[BaseResource]) -> bool: ...


class BaseCountMixin[Filter: BaseFilter, View: BaseView](BaseMixin):
    """
    Mixin to add to a Centreon client a count method via heritage
    """

    filter_cls: ClassVar[type[Filter]]
    view_cls: ClassVar[type[View]]

    @classmethod
    @abstractmethod
    async def count(cls, filters: Sequence[Filter] | None = None) -> View: ...


def dispatch(
    models: Sequence[type[BaseMixin]],
    mixins: Sequence[type[BaseMixin]],
) -> dict[type[BaseMixin], list[type[Any]]]:
    """
    For each mixin, list the models inheriting it, directly or not (a PutMixin model belongs to
    BaseUpdateMixin), in the given models order: it becomes the order of the tools' model_type
    enums. Models are typed `type[Any]` so that callers can annotate each list with its own mixin.
    """
    return {mixin: [model for model in models if issubclass(model, mixin)] for mixin in mixins}
