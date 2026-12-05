import tempfile
import unittest
from pathlib import Path

from slr_engine.core.store import create_project, list_projects, open_store


class ProjectTests(unittest.TestCase):
    def test_project_survives_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with open_store(root) as db:
                project_id = create_project(db, "Nghiên cứu bảo tàng")
            with open_store(root) as db:
                self.assertEqual(list_projects(db)[0].id, project_id)
                self.assertEqual(list_projects(db)[0].title, "Nghiên cứu bảo tàng")

    def test_two_projects_have_separate_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "Dữ liệu nghiên cứu"
            with open_store(root) as db:
                first = create_project(db, "Cùng tên")
                second = create_project(db, "Cùng tên")
                self.assertNotEqual(first, second)
                self.assertNotEqual(db.artifact_dir(first), db.artifact_dir(second))
                self.assertTrue(db.artifact_dir(first).is_dir())
                self.assertTrue(db.artifact_dir(second).is_dir())
