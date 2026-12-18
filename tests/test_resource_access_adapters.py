from types import SimpleNamespace

import pytest

from app.services.resource_access import ResourceAccessAdapter
from app.utils.errors import NotFoundError


def test_external_url_adapter_returns_a_safe_http_redirect(app):
    resource = SimpleNamespace(resource_type='URL', location='https://learning.example.org/guide')
    with app.test_request_context('/'):
        response = ResourceAccessAdapter.open(resource)
    assert response.status_code == 302
    assert response.location == resource.location


@pytest.mark.parametrize('location', ['javascript:alert(1)', '//example.org/path', 'https://user:pass@example.org/'])
def test_external_url_adapter_rejects_invalid_stored_locations(app, location):
    resource = SimpleNamespace(resource_type='URL', location=location)
    with app.test_request_context('/'):
        with pytest.raises(NotFoundError, match='unavailable'):
            ResourceAccessAdapter.open(resource)


def test_unknown_resource_type_is_not_opened(app):
    resource = SimpleNamespace(resource_type='VIDEO', location='https://example.org/video')
    with app.test_request_context('/'):
        with pytest.raises(NotFoundError, match='unavailable'):
            ResourceAccessAdapter.open(resource)
