import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server


@pytest.fixture
def client(tmp_path, monkeypatch):
    """İndirme klasörü yerine geçici klasör kullanır; ağa hiç çıkılmaz."""
    monkeypatch.setattr(server, 'DOWNLOAD_DIR', str(tmp_path))
    monkeypatch.setattr(server, 'completed_files', {})
    return server.app.test_client()


def finished(task_id, path, age=0):
    server.completed_files[task_id] = (str(path), time.time() - age)


def test_biten_dosya_bir_kez_indirilir(client, tmp_path):
    path = tmp_path / 'video.mp4'
    path.write_bytes(b'icerik')
    finished('gorev1', path)

    res = client.get('/api/get-file?task=gorev1')
    assert res.status_code == 200
    assert res.data == b'icerik'
    res.close()

    assert client.get('/api/get-file?task=gorev1').status_code == 404


def test_istemci_dosya_yolu_veremez(client, tmp_path):
    path = tmp_path / 'video.mp4'
    path.write_bytes(b'icerik')
    assert client.get(f'/api/get-file?task={path}').status_code == 404
    assert client.get('/api/get-file?task=../server.py').status_code == 404


def test_indirme_klasoru_disindaki_dosya_verilmez(client):
    finished('gorev2', os.path.abspath(server.__file__))
    assert client.get('/api/get-file?task=gorev2').status_code == 404
    assert os.path.exists(server.__file__)


def test_suresi_dolan_dosya_silinir(client, tmp_path):
    old, new = tmp_path / 'eski.mp4', tmp_path / 'yeni.mp4'
    old.write_bytes(b'x')
    new.write_bytes(b'x')
    finished('eski', old, age=server.COMPLETED_TTL + 1)
    finished('yeni', new)

    server.sweep_expired_files()

    assert not old.exists()
    assert new.exists()
    assert list(server.completed_files) == ['yeni']


def test_baglanti_verilmezse_hata_doner(client):
    assert client.post('/api/fetch', json={}).status_code == 400


def test_bilinmeyen_gorevin_ilerlemesi_hata_bildirir(client):
    assert '"status": "error"' in client.get('/api/progress/yok').get_data(as_text=True)
