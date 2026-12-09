from typing import TYPE_CHECKING, Literal

from centreon_mcp.types.monitoring.status.host import HostStatusCount
from centreon_mcp.types.monitoring.status.service import ServiceStatusCount
from centreon_mcp.utils.base import BaseFilter, BaseView, union
from centreon_mcp.utils.mixins.base import BaseCountMixin, dispatch

# The tools expose their model_type enums in this order: append new clients to keep it
MODELS = dispatch(
    [HostStatusCount, ServiceStatusCount],
    [BaseCountMixin],
)

MODELS_MIXIN_COUNT: dict[str, type[BaseCountMixin]] = {
    model.model_type: model for model in MODELS[BaseCountMixin]
}

if TYPE_CHECKING:
    ResourceStatusCountModelType = str
    ResourceStatusCountFilter = BaseFilter
    ResourceStatusCount = BaseView
else:
    ResourceStatusCountModelType = Literal[tuple(MODELS_MIXIN_COUNT)]
    ResourceStatusCountFilter = union(model.filter_cls for model in MODELS_MIXIN_COUNT.values())
    ResourceStatusCount = union(
        (model.view_cls for model in MODELS_MIXIN_COUNT.values()), discriminated=False
    )
