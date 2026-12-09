from centreon_mcp.types.configuration.command import Command
from centreon_mcp.types.configuration.host import Host
from centreon_mcp.types.configuration.host_category import HostCategory
from centreon_mcp.types.configuration.monitoring_server import MonitoringServer
from centreon_mcp.utils.mixins.base import (
    BaseCreateMixin,
    BaseDeleteMixin,
    BaseListMixin,
    BaseUpdateMixin,
    dispatch,
)


async def test_dispatch():

    # Setup args: HostCategory updates via BasePutMixin, Host via BasePatchMixin
    models = [Command, Host, HostCategory, MonitoringServer]
    mixins = [BaseListMixin, BaseCreateMixin, BaseUpdateMixin, BaseDeleteMixin]

    # Call test function
    result = dispatch(models, mixins)

    # Assert every mixin gets the models inheriting it, directly or not, in the models order
    assert result == {
        BaseListMixin: [Command, Host, HostCategory, MonitoringServer],
        BaseCreateMixin: [Command, Host, HostCategory],
        BaseUpdateMixin: [Host, HostCategory],
        BaseDeleteMixin: [Host, HostCategory],
    }
