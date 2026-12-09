from pydantic import BaseModel

from centreon_mcp.auth.models import Tenant
from centreon_mcp.utils.request import request


class Version(BaseModel):
    version: str
    major: str
    minor: str
    fix: str


class Platform:
    """
    Client of the Centreon platform endpoints.
    """

    @staticmethod
    async def get_web_version(tenant: Tenant) -> Version:
        """
        Get platform web version.
        """
        content = await request("GET", "api/latest/platform/versions", tenant=tenant)
        return Version(**content["web"])
