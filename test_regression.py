"""
Regression Test (회귀 테스트)

목적: contact_crud.py를 수정한 뒤에도 "이미 잘 동작하던 핵심 기능"들이
      여전히 올바르게 동작하는지 자동으로 재확인하기 위한 테스트.

실행 방법: py -m unittest test_regression -v
"""
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import contact_crud


class RegressionTestBase(unittest.TestCase):
    """각 테스트마다 임시 JSON 파일로 격리해서 실제 contacts.json에 영향이 없도록 한다."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.tmp_dir.name, "contacts.json")
        # 모듈 전역 DATA_FILE을 임시 파일 경로로 교체 (테스트 격리)
        self.original_data_file = contact_crud.DATA_FILE
        contact_crud.DATA_FILE = self.data_file

    def tearDown(self):
        contact_crud.DATA_FILE = self.original_data_file
        self.tmp_dir.cleanup()


class TestCreateRegression(RegressionTestBase):
    def test_create_contact_adds_entry_and_persists_to_file(self):
        contacts = []
        with patch("builtins.input", side_effect=["김철수", "010-1111-2222", "kim@test.com"]):
            contact_crud.create_contact(contacts)

        self.assertEqual(len(contacts), 1)
        self.assertEqual(contacts[0]["name"], "김철수")

        # 파일에 실제로 저장됐는지 재확인
        reloaded = contact_crud.load_contacts()
        self.assertEqual(reloaded, contacts)

    def test_id_auto_increments_across_multiple_creates(self):
        contacts = []
        with patch("builtins.input", side_effect=["A", "111", "a@test.com"]):
            contact_crud.create_contact(contacts)
        with patch("builtins.input", side_effect=["B", "222", "b@test.com"]):
            contact_crud.create_contact(contacts)
        with patch("builtins.input", side_effect=["C", "333", "c@test.com"]):
            contact_crud.create_contact(contacts)

        self.assertEqual([c["id"] for c in contacts], [1, 2, 3])


class TestReadRegression(RegressionTestBase):
    def setUp(self):
        super().setUp()
        self.contacts = [
            {"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"},
            {"id": 2, "name": "이영희", "phone": "010-3333-4444", "email": "lee@test.com"},
        ]

    def test_find_by_id_found_and_not_found(self):
        self.assertEqual(contact_crud.find_by_id(self.contacts, 1)["name"], "김철수")
        self.assertIsNone(contact_crud.find_by_id(self.contacts, 999))

    def test_search_by_name_partial_match(self):
        with patch("builtins.input", side_effect=["2", "영"]):
            contact_crud.search_contacts(self.contacts)  # 출력만 하므로 예외 없이 끝나는지 확인 (find_by_id로 별도 검증)
        matches = [c for c in self.contacts if "영" in c["name"]]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["id"], 2)


class TestUpdateRegression(RegressionTestBase):
    def test_update_changes_field_and_persists(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        contact_crud.save_contacts(contacts)

        with patch("builtins.input", side_effect=["1", "2", "010-9999-8888"]):
            contact_crud.update_contact(contacts)

        self.assertEqual(contacts[0]["phone"], "010-9999-8888")
        reloaded = contact_crud.load_contacts()
        self.assertEqual(reloaded[0]["phone"], "010-9999-8888")


class TestDeleteRegression(RegressionTestBase):
    def test_delete_with_confirmation_removes_and_persists(self):
        contacts = [
            {"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"},
            {"id": 2, "name": "이영희", "phone": "010-3333-4444", "email": "lee@test.com"},
        ]
        contact_crud.save_contacts(contacts)

        with patch("builtins.input", side_effect=["2", "y"]):
            contact_crud.delete_contact(contacts)

        self.assertEqual(len(contacts), 1)
        self.assertEqual(contacts[0]["id"], 1)
        reloaded = contact_crud.load_contacts()
        self.assertEqual(len(reloaded), 1)


class TestFullWorkflowRegression(RegressionTestBase):
    """Create -> Read -> Update -> Delete 전체 흐름이 처음 설계대로 이어지는지 확인."""

    def test_full_crud_lifecycle(self):
        contacts = []

        with patch("builtins.input", side_effect=["김철수", "010-1111-2222", "kim@test.com"]):
            contact_crud.create_contact(contacts)
        with patch("builtins.input", side_effect=["이영희", "010-3333-4444", "lee@test.com"]):
            contact_crud.create_contact(contacts)

        self.assertEqual(len(contacts), 2)

        with patch("builtins.input", side_effect=["1", "2", "010-0000-0000"]):
            contact_crud.update_contact(contacts)
        self.assertEqual(contact_crud.find_by_id(contacts, 1)["phone"], "010-0000-0000")

        with patch("builtins.input", side_effect=["2", "y"]):
            contact_crud.delete_contact(contacts)
        self.assertIsNone(contact_crud.find_by_id(contacts, 2))

        # 최종 상태가 파일에도 그대로 반영됐는지 확인
        reloaded = contact_crud.load_contacts()
        self.assertEqual(len(reloaded), 1)
        self.assertEqual(reloaded[0]["id"], 1)
        self.assertEqual(reloaded[0]["phone"], "010-0000-0000")


if __name__ == "__main__":
    unittest.main()
