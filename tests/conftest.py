import os

os.environ.update(
    {
        "CENTREON_BASE_URL": "http://centreon.example.com",
        "CENTREON_API_TOKEN": "env-token",
        "CENTREON_API_VERSION": "25.10",
        "CENTREON_MCP_HOST": "localhost",
        "CENTREON_MCP_PORT": "8000",
        "CENTREON_MCP_LOG_LEVEL": "INFO",
        "CENTREON_TLS_SECURE": "True",
        "CENTREON_CA_BUNDLE": "",
    }
)
