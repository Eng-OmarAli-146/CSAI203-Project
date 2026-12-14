from pathlib import Path

import pytest

from app.services.content_service import ContentService
from tests.test_content import add_resource, make_tree


@pytest.mark.parametrize('url', ['http://[invalid', 'https://example.com:bad', 'https://user:pass@example.com/'])
def test_malformed_or_credentialed_resource_url_is_rejected(admin_client, url):
    _, _, topic = make_tree()
    response = add_resource(admin_client, topic.topic_id, title='Invalid', resource_type='URL', url=url)
    assert response.status_code == 200
    assert b'valid link' in response.data


def test_delete_file_does_not_escape_upload_directory(app, tmp_path):
    outside = tmp_path / 'outside.pdf'
    outside.write_bytes(b'keep')
    ContentService._delete_file('../outside.pdf')
    assert outside.read_bytes() == b'keep'


def test_delete_file_does_not_follow_symlink(app, tmp_path):
    outside = tmp_path / 'outside.pdf'
    outside.write_bytes(b'keep')
    link = Path(app.config['UPLOAD_FOLDER']) / 'link.pdf'
    link.symlink_to(outside)
    ContentService._delete_file('link.pdf')
    assert outside.read_bytes() == b'keep'
