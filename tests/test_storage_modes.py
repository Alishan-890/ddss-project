import hashlib
import importlib
import shutil

import openpyxl
from fastapi.testclient import TestClient

from backend import storage


def _file_hash(path):
    return hashlib.sha256(path.read_bytes()).digest()


def test_local_initialization_creates_missing_workbook_structure(monkeypatch, tmp_path):
    records_path = tmp_path / "records.xlsx"
    uploads_path = tmp_path / "uploads"
    monkeypatch.setattr(storage, "RECORDS_EXCEL_PATH", records_path)
    monkeypatch.setattr(storage, "UPLOADS_DIR", uploads_path)
    monkeypatch.setattr(storage, "ACTIVITY_LOG_PATH", tmp_path / "activity_log.txt")

    storage.init_storage(read_only=False)

    workbook = openpyxl.load_workbook(records_path, read_only=True)
    assert "Queue" in workbook.sheetnames
    assert "Participation History" in workbook.sheetnames
    assert uploads_path.is_dir()


def test_vercel_initialization_reads_without_saving(monkeypatch, tmp_path):
    records_path = tmp_path / "records.xlsx"
    shutil.copy2(storage.RECORDS_EXCEL_PATH, records_path)
    before_hash = _file_hash(records_path)
    uploads_path = tmp_path / "uploads"
    before_sheets = openpyxl.load_workbook(records_path, read_only=True).sheetnames
    save_called = False

    def fail_save(*args, **kwargs):
        nonlocal save_called
        save_called = True
        raise AssertionError("Vercel initialization must not save records.xlsx")

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setattr(storage, "RECORDS_EXCEL_PATH", records_path)
    monkeypatch.setattr(storage, "UPLOADS_DIR", uploads_path)
    monkeypatch.setattr(openpyxl.workbook.workbook.Workbook, "save", fail_save)

    storage.init_storage()

    assert not save_called
    assert _file_hash(records_path) == before_hash
    assert openpyxl.load_workbook(records_path, read_only=True).sheetnames == before_sheets
    assert not uploads_path.exists()


def test_vercel_backend_import_and_health_do_not_save(monkeypatch, tmp_path):
    records_path = tmp_path / "records.xlsx"
    shutil.copy2(storage.RECORDS_EXCEL_PATH, records_path)
    before_hash = _file_hash(records_path)
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setattr(storage, "RECORDS_EXCEL_PATH", records_path)
    monkeypatch.setattr(storage, "UPLOADS_DIR", tmp_path / "uploads")
    monkeypatch.setattr(storage, "ACTIVITY_LOG_PATH", tmp_path / "activity_log.txt")

    def fail_save(*args, **kwargs):
        raise AssertionError("Vercel backend import must not save records.xlsx")

    monkeypatch.setattr(openpyxl.workbook.workbook.Workbook, "save", fail_save)
    import backend.main

    module = importlib.reload(backend.main)
    response = TestClient(module.app).get("/health")
    assert response.status_code == 200
    assert _file_hash(records_path) == before_hash
