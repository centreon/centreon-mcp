from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseParams, BaseView
from centreon_mcp.utils.mixins.v25_10 import CreateMixin, DeleteMixin, ListMixin

DESCRIPTION = {
    "name": "Name for this service category",
    "alias": "Alias for this service category",
    "is_activated": "Whether this service category is enabled or not",
}


class ServiceCategoryOrder(BaseOrder):
    model_type: Literal["service_category"] = "service_category"

    field: Literal["id", "name", "alias", "is_activated"] = "name"


class ServiceCategoryFilter(BaseFilter):
    model_type: Literal["service_category"] = "service_category"

    service_category_id: int | None = Field(default=None, serialization_alias="id $eq")
    service_category_name: str | None = Field(default=None, serialization_alias="name $lk")
    service_category_alias: str | None = Field(default=None, serialization_alias="alias $lk")
    service_category_is_activated: bool | None = Field(
        default=None, serialization_alias="is_activated $eq"
    )
    host_id: int | None = Field(default=None, serialization_alias="host.id $eq")
    host_name: str | None = Field(default=None, serialization_alias="host.name $lk")
    host_group_id: int | None = Field(default=None, serialization_alias="hostgroup.id $eq")
    host_group_name: str | None = Field(default=None, serialization_alias="hostgroup.name $lk")
    host_category_id: int | None = Field(default=None, serialization_alias="hostcategory.id $eq")
    host_category_name: str | None = Field(
        default=None, serialization_alias="hostcategory.name $lk"
    )
    service_group_id: int | None = Field(default=None, serialization_alias="servicegroup.id $eq")
    service_group_name: str | None = Field(
        default=None, serialization_alias="servicegroup.name $lk"
    )


class ServiceCategoryBaseParams(BaseParams):
    model_type: Literal["service_category"] = "service_category"

    is_activated: bool = Field(default=True, description=DESCRIPTION["is_activated"])


class ServiceCategoryFullParams(ServiceCategoryBaseParams):
    name: str = Field(description=DESCRIPTION["name"])
    alias: str = Field(description=DESCRIPTION["alias"])


class ServiceCategoryView(BaseView):
    id: int
    name: str
    alias: str
    is_activated: bool


class ServiceCategory(
    CreateMixin[ServiceCategoryFullParams],
    ListMixin[ServiceCategoryFilter, ServiceCategoryOrder, ServiceCategoryView],
    DeleteMixin,
):
    """
    Client of the Centreon `configuration/services/categories` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/configuration/services/categories"
    model_type: ClassVar[str] = "service_category"

    view_cls: ClassVar[type[ServiceCategoryView]] = ServiceCategoryView
    order_cls: ClassVar[type[ServiceCategoryOrder]] = ServiceCategoryOrder
    filter_cls: ClassVar[type[ServiceCategoryFilter]] = ServiceCategoryFilter
    full_params_cls: ClassVar[type[ServiceCategoryFullParams]] = ServiceCategoryFullParams
