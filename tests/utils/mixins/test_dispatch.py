from centreon_mcp.types.configuration.command import Command
from centreon_mcp.types.configuration.host import Host
from centreon_mcp.types.configuration.host_category import HostCategory
from centreon_mcp.types.configuration.monitoring_server import MonitoringServer
from centreon_mcp.utils.mixins import (
    CreateMixin,
    DeleteMixin,
    ListMixin,
    UpdateMixin,
    dispatch,
)


async def test_dispatch():

    # Setup args: HostCategory updates via PutMixin, Host via PatchMixin
    models = [Command, Host, HostCategory, MonitoringServer]
    mixins = [ListMixin, CreateMixin, UpdateMixin, DeleteMixin]

    # Call test function
    result = dispatch(models, mixins)

    # Assert every mixin gets the models inheriting it, directly or not, in the models order
    assert result == {
        ListMixin: [Command, Host, HostCategory, MonitoringServer],
        CreateMixin: [Command, Host, HostCategory],
        UpdateMixin: [Host, HostCategory],
        DeleteMixin: [Host, HostCategory],
    }
