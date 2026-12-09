from typing import TYPE_CHECKING, Literal

from centreon_mcp.types.configuration.command import Command
from centreon_mcp.types.configuration.host import Host
from centreon_mcp.types.configuration.host_category import HostCategory
from centreon_mcp.types.configuration.host_group import HostGroup
from centreon_mcp.types.configuration.host_severity import HostSeverity
from centreon_mcp.types.configuration.host_template import HostTemplate
from centreon_mcp.types.configuration.monitoring_server import MonitoringServer
from centreon_mcp.types.configuration.service import Service
from centreon_mcp.types.configuration.service_category import ServiceCategory
from centreon_mcp.types.configuration.service_group import ServiceGroup
from centreon_mcp.types.configuration.service_severity import ServiceSeverity
from centreon_mcp.types.configuration.service_template import ServiceTemplate
from centreon_mcp.types.configuration.time_period import TimePeriod
from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseParams, BaseView, union
from centreon_mcp.utils.mixins.base import (
    BaseCreateMixin,
    BaseDeleteMixin,
    BaseListMixin,
    BaseUpdateMixin,
    dispatch,
)

# Sorted by model_type: the tools expose their model_type enums in this order
MODELS = dispatch(
    [
        Command,
        Host,
        HostCategory,
        HostGroup,
        HostSeverity,
        HostTemplate,
        MonitoringServer,
        Service,
        ServiceCategory,
        ServiceGroup,
        ServiceSeverity,
        ServiceTemplate,
        TimePeriod,
    ],
    [BaseListMixin, BaseCreateMixin, BaseUpdateMixin, BaseDeleteMixin],
)

MODELS_MIXIN_LIST: dict[str, type[BaseListMixin]] = {
    model.model_type: model for model in MODELS[BaseListMixin]
}
MODELS_MIXIN_CREATE: dict[str, type[BaseCreateMixin]] = {
    model.model_type: model for model in MODELS[BaseCreateMixin]
}
MODELS_MIXIN_UPDATE: dict[str, type[BaseUpdateMixin]] = {
    model.model_type: model for model in MODELS[BaseUpdateMixin]
}
MODELS_MIXIN_DELETE: dict[str, type[BaseDeleteMixin]] = {
    model.model_type: model for model in MODELS[BaseDeleteMixin]
}

if TYPE_CHECKING:
    ConfigurationListModelType = str
    ConfigurationCreateModelType = str
    ConfigurationUpdateModelType = str
    ConfigurationDeleteModelType = str
    ConfigurationFilter = BaseFilter
    ConfigurationOrder = BaseOrder
    ConfigurationFullParams = BaseParams
    ConfigurationPartialParams = BaseParams
    Configuration = BaseView
else:
    ConfigurationListModelType = Literal[tuple(MODELS_MIXIN_LIST)]
    ConfigurationCreateModelType = Literal[tuple(MODELS_MIXIN_CREATE)]
    ConfigurationUpdateModelType = Literal[tuple(MODELS_MIXIN_UPDATE)]
    ConfigurationDeleteModelType = Literal[tuple(MODELS_MIXIN_DELETE)]
    ConfigurationFilter = union(model.filter_cls for model in MODELS_MIXIN_LIST.values())
    ConfigurationOrder = union(model.order_cls for model in MODELS_MIXIN_LIST.values())
    ConfigurationFullParams = union(model.full_params_cls for model in MODELS_MIXIN_CREATE.values())
    ConfigurationPartialParams = union(
        model.partial_params_cls for model in MODELS_MIXIN_UPDATE.values()
    )
    Configuration = union(
        (model.view_cls for model in MODELS_MIXIN_LIST.values()), discriminated=False
    )
