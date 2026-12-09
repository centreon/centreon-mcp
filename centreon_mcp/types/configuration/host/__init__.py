import importlib

from centreon_mcp import settings

# The module of the configured API version: v26_10 for 26.10
Host = importlib.import_module(f"{__name__}.v{settings.api_version.replace('.', '_')}").Host
