#!/usr/bin/env bash
set -euo pipefail

: "${ORACLE_USER:?Must provide ORACLE_USER}"
: "${ORACLE_PASSWORD:?Must provide ORACLE_PASSWORD}"
: "${ORACLE_CONNECT_DESCRIPTOR:?Must provide ORACLE_CONNECT_DESCRIPTOR}"
: "${SQLCL_MCP_PORT:?Must provide SQLCL_MCP_PORT}"

# SQLcl MCP is available starting with SQLcl 24.3.
# The -mcp switch exposes a Model Context Protocol server that tools can connect to via WebSocket.
cat <<'BANNER'
=====================================================
Starting Oracle SQLcl MCP bridge
=====================================================
BANNER

EXEC="${SQLCL_HOME}/bin/sql"
if [[ ! -x "${EXEC}" ]]; then
  echo "Unable to find sqlcl executable at ${EXEC}" >&2
  exit 1
fi

${EXEC} "${ORACLE_USER}/${ORACLE_PASSWORD}@${ORACLE_CONNECT_DESCRIPTOR}" -mcp=${SQLCL_MCP_PORT} -mcp.protocol=websocket -mcp.bind=0.0.0.0
