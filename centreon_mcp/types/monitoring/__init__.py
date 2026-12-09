from typing import TYPE_CHECKING, Literal

from centreon_mcp.types.monitoring.host_group import HostGroup
from centreon_mcp.types.monitoring.monitoring_server import MonitoringServer
from centreon_mcp.types.monitoring.servicegroup import ServiceGroup
from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseView, union
from centreon_mcp.utils.mixins.base import BaseListMixin, dispatch

# The tools expose their model_type enums in this order: append new clients to keep it
MODELS = dispatch(
    [HostGroup, ServiceGroup, MonitoringServer],
    [BaseListMixin],
)

MODELS_MIXIN_LIST: dict[str, type[BaseListMixin]] = {
    model.model_type: model for model in MODELS[BaseListMixin]
}

if TYPE_CHECKING:
    MonitoringListModelType = str
    MonitoringFilter = BaseFilter
    MonitoringOrder = BaseOrder
    Monitoring = BaseView
else:
    MonitoringListModelType = Literal[tuple(MODELS_MIXIN_LIST)]
    MonitoringFilter = union(model.filter_cls for model in MODELS_MIXIN_LIST.values())
    MonitoringOrder = union(model.order_cls for model in MODELS_MIXIN_LIST.values())
    Monitoring = union(
        (model.view_cls for model in MODELS_MIXIN_LIST.values()), discriminated=False
    )
