from typing import TYPE_CHECKING, Literal

from centreon_mcp.types.monitoring.actions.acknowledgement import Acknowledgement
from centreon_mcp.types.monitoring.actions.check import Check
from centreon_mcp.types.monitoring.actions.comment import Comment
from centreon_mcp.types.monitoring.actions.downtime import Downtime
from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseParams, BaseView, union
from centreon_mcp.utils.mixins.base import BaseDeleteMixin, BaseListMixin, BaseSetMixin, dispatch

# The tools expose their model_type enums in this order: append new clients to keep it
MODELS = dispatch(
    [Acknowledgement, Downtime, Comment, Check],
    [BaseListMixin, BaseSetMixin, BaseDeleteMixin],
)

MODELS_MIXIN_LIST: dict[str, type[BaseListMixin]] = {
    model.model_type: model for model in MODELS[BaseListMixin]
}
MODELS_MIXIN_SET: dict[str, type[BaseSetMixin]] = {
    model.model_type: model for model in MODELS[BaseSetMixin]
}
MODELS_MIXIN_DELETE: dict[str, type[BaseDeleteMixin]] = {
    model.model_type: model for model in MODELS[BaseDeleteMixin]
}

if TYPE_CHECKING:
    MonitoringActionListModelType = str
    MonitoringActionSetModelType = str
    MonitoringActionDeleteModelType = str
    MonitoringActionFilter = BaseFilter
    MonitoringActionOrder = BaseOrder
    MonitoringActionParams = BaseParams
    MonitoringAction = BaseView
else:
    MonitoringActionListModelType = Literal[tuple(MODELS_MIXIN_LIST)]
    MonitoringActionSetModelType = Literal[tuple(MODELS_MIXIN_SET)]
    MonitoringActionDeleteModelType = Literal[tuple(MODELS_MIXIN_DELETE)]
    MonitoringActionFilter = union(model.filter_cls for model in MODELS_MIXIN_LIST.values())
    MonitoringActionOrder = union(model.order_cls for model in MODELS_MIXIN_LIST.values())
    MonitoringActionParams = union(model.params_cls for model in MODELS_MIXIN_SET.values())
    MonitoringAction = union(
        (model.view_cls for model in MODELS_MIXIN_LIST.values()), discriminated=False
    )
