"""Adapters that expose one resource-opening contract for different storage types."""
from abc import ABC, abstractmethod
from urllib.parse import urlparse

from flask import current_app, redirect, send_from_directory

from app.utils.errors import NotFoundError


class ResourceAdapter(ABC):
    """Adapt a stored learning resource to an HTTP response."""

    @abstractmethod
    def open(self, resource):
        raise NotImplementedError


class UploadedPdfAdapter(ResourceAdapter):
    def open(self, resource):
        return send_from_directory(current_app.config['UPLOAD_FOLDER'], resource.location)


class ExternalUrlAdapter(ResourceAdapter):
    def open(self, resource):
        try:
            parsed = urlparse(resource.location)
            valid = (parsed.scheme in ('http', 'https') and parsed.hostname
                     and not parsed.username and not parsed.password
                     and not any(char.isspace() or ord(char) < 32 for char in resource.location))
            parsed.port  # Access validates malformed and out-of-range ports.
        except (TypeError, ValueError):
            valid = False
        if not valid:
            raise NotFoundError('This resource is unavailable.')
        return redirect(resource.location)


class ResourceAccessAdapter:
    """Select a type-specific adapter behind a stable route-facing interface."""

    _adapters = {
        'PDF': UploadedPdfAdapter(),
        'URL': ExternalUrlAdapter(),
    }

    @classmethod
    def open(cls, resource):
        adapter = cls._adapters.get(resource.resource_type)
        if adapter is None:
            raise NotFoundError('This resource is unavailable.')
        return adapter.open(resource)
