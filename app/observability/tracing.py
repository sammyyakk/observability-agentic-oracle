"""OpenTelemetry helpers."""

from __future__ import annotations

from threading import Lock

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.langchain import LangchainInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app.config import Settings

_tracer_lock = Lock()
_configured = False


def setup_tracing(settings: Settings) -> None:
    """Configure OpenTelemetry once per process."""

    global _configured
    if _configured:
        return

    with _tracer_lock:
        if _configured:
            return

        resource = Resource.create(
            {
                "service.name": settings.otel_service_name,
                "deployment.environment": settings.environment,
            }
        )
        provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(
            endpoint=settings.otel_exporter_otlp_endpoint,
            timeout=settings.otel_exporter_otlp_timeout,
        )
        provider.add_span_processor(BatchSpanProcessor(exporter))
        trace.set_tracer_provider(provider)

        RequestsInstrumentor().instrument()
        LangchainInstrumentor().instrument()

        _configured = True


def get_tracer(name: str):
    """Return a tracer bound to the configured provider."""

    return trace.get_tracer(name)
