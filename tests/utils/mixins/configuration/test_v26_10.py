import pytest

from centreon_mcp.types.configuration.host.v26_10 import (
    Host,
    HostFilter,
    HostFullParams,
    HostNotifications,
    HostPartialParams,
)

from ..base.v26_10 import (
    TestCreateMixinBase,
    TestDeleteMixinBase,
    TestListMixinBase,
    TestPatchMixinBase,
)


@pytest.mark.parametrize(
    "model,params,endpoint",
    [
        (Host, HostFullParams.model_construct(), "api/configuration/hosts"),
    ],
)
class TestCreateMixinConfiguration(TestCreateMixinBase):
    __test__ = True


@pytest.mark.parametrize(
    "model,endpoint",
    [
        (Host, "api/configuration/hosts"),
    ],
)
class TestDeleteMixinConfiguration(TestDeleteMixinBase):
    __test__ = True


@pytest.mark.parametrize(
    "model,params,endpoint",
    [
        (
            Host,
            HostPartialParams(alias="host_alias", notifications=HostNotifications(enabled="true")),
            "api/configuration/hosts",
        ),
    ],
)
class TestPatchMixinConfiguration(TestPatchMixinBase):
    __test__ = True


@pytest.mark.parametrize(
    "model,filters,params,endpoint,payload",
    [
        (
            Host,
            [HostFilter(host_name="host%", host_group_id=4, is_activated=True)],
            {"name[lk]": "host%", "group_id": 4, "activated": True},
            "api/configuration/hosts",
            {
                "@type": "HostCollectionOutput",
                "id": 10,
                "name": "host_name",
                "alias": None,
                "address": "127.0.0.1",
                "activated": True,
                "poller": {"id": 1, "name": "poller_name"},
                "templates": [{"id": 3, "name": "template_name"}],
            },
        ),
    ],
)
class TestListMixinConfiguration(TestListMixinBase):
    __test__ = True
