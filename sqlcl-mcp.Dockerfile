# syntax=docker/dockerfile:1.7
# Oracle SQLcl is licensed separately. Download sqlcl-<version>.zip from Oracle and
# place it at deps/sqlcl.zip before building this image.
FROM oraclelinux:9-slim

ARG SQLCL_ZIP=/tmp/sqlcl.zip
ENV SQLCL_HOME=/opt/sqlcl

RUN microdnf install -y unzip java-17-openjdk && microdnf clean all

COPY deps/sqlcl.zip ${SQLCL_ZIP}
RUN unzip ${SQLCL_ZIP} -d /opt \
    && mv /opt/sqlcl* ${SQLCL_HOME} \
    && rm -f ${SQLCL_ZIP}

COPY scripts/sqlcl-mcp-entrypoint.sh /usr/local/bin/start-sqlcl-mcp.sh
RUN chmod +x /usr/local/bin/start-sqlcl-mcp.sh

ENV ORACLE_USER=observability_app \
    ORACLE_PASSWORD=supersecret \
    ORACLE_CONNECT_DESCRIPTOR=//oracle-db:1521/FREEPDB1 \
    SQLCL_MCP_PORT=2025

EXPOSE 2025
ENTRYPOINT ["/usr/local/bin/start-sqlcl-mcp.sh"]
