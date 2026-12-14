import io
from pathlib import Path

import pytest
from werkzeug.datastructures import FileStorage

from app.services.content_service import ContentService, content_repository
from tests.test_content import PDF, make_tree


def upload(name):
    return FileStorage(stream=io.BytesIO(PDF), filename=name)


def test_failed_new_resource_commit_removes_uploaded_file(app, monkeypatch):
    _, _, topic = make_tree()
    def fail_commit():
        raise RuntimeError('database failure')
    monkeypatch.setattr(content_repository, 'commit', fail_commit)
    with pytest.raises(RuntimeError, match='database failure'):
        ContentService.create_resource(topic.topic_id, 'Notes', 'PDF', None, upload('notes.pdf'))
    assert list(Path(app.config['UPLOAD_FOLDER']).iterdir()) == []


def test_failed_replacement_keeps_original_and_removes_new_file(app, monkeypatch):
    _, _, topic = make_tree()
    resource = ContentService.create_resource(topic.topic_id, 'Notes', 'PDF', None, upload('first.pdf'))
    old_name = resource.location
    def fail_commit():
        raise RuntimeError('database failure')
    monkeypatch.setattr(content_repository, 'commit', fail_commit)
    with pytest.raises(RuntimeError, match='database failure'):
        ContentService.update_resource(resource.resource_id, 'Notes', 'PDF', None, upload('second.pdf'))
    assert [path.name for path in Path(app.config['UPLOAD_FOLDER']).iterdir()] == [old_name]
    assert ContentService.get_resource(resource.resource_id).location == old_name
