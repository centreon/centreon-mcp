from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.types.monitoring.status.base import BaseStatusCountView
from centreon_mcp.utils.base import BaseFilter
from centreon_mcp.utils.mixins.v25_10 import CountMixin


class ServiceStatusCountFilter(BaseFilter):
    model_type: Literal["service"] = "service"

    host_name: str | None = Field(default=None, serialization_alias="host.name $lk")
    host_group_id: int | None = Field(default=None, serialization_alias="host_group.id $eq")
    host_group_name: str | None = Field(default=None, serialization_alias="host_group.name $lk")
    host_category_id: int | None = Field(default=None, serialization_alias="host_category.id $eq")
    host_category_name: str | None = Field(
        default=None, serialization_alias="host_category.name $lk"
    )
    service_group_id: int | None = Field(default=None, serialization_alias="service_group.id $eq")
    service_group_name: str | None = Field(
        default=None, serialization_alias="service_group.name $lk"
    )
    service_category_id: int | None = Field(
        default=None, serialization_alias="service_category.id $eq"
    )
    service_category_name: str | None = Field(
        default=None, serialization_alias="service_category.name $lk"
    )


class ServiceStatusCountView(BaseStatusCountView):
    total: int
    pending: int
    critical: int
    unknown: int
    ok: int
    warning: int


class ServiceStatusCount(CountMixin[ServiceStatusCountFilter, ServiceStatusCountView]):
    """
    Client of the Centreon `monitoring/services/status` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/services/status"
    model_type: ClassVar[str] = "service"

    view_cls: ClassVar[type[ServiceStatusCountView]] = ServiceStatusCountView
    filter_cls: ClassVar[type[ServiceStatusCountFilter]] = ServiceStatusCountFilter
