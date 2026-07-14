"""
Safety Test (안전성 테스트)

목적: 잘못된 입력, 존재하지 않는 데이터, 손상된 파일 등
      "예상 밖의 상황"에서도 contact_crud.py가 죽지 않고
      데이터를 안전하게 지키는지 확인하는 테스트.

실행 방법: py -m unittest test_safety -v
"""
import os
import tempfile
import unittest
from unittest.mock import patch

import contact_crud


class SafetyTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.tmp_dir.name, "contacts.json")
        self.original_data_file = contact_crud.DATA_FILE
        contact_crud.DATA_FILE = self.data_file

    def tearDown(self):
        contact_crud.DATA_FILE = self.original_data_file
        self.tmp_dir.cleanup()


class TestCreateSafety(SafetyTestBase):
    def test_empty_name_is_rejected_without_crash(self):
        contacts = []
        with patch("builtins.input", side_effect=["", "010-1111-2222", "kim@test.com"]):
            contact_crud.create_contact(contacts)
        self.assertEqual(contacts, [])  # 저장되지 않아야 함

    def test_whitespace_only_name_is_rejected(self):
        contacts = []
        with patch("builtins.input", side_effect=["   ", "010-1111-2222", "kim@test.com"]):
            contact_crud.create_contact(contacts)
        self.assertEqual(contacts, [])


class TestSearchSafety(SafetyTestBase):
    def test_non_numeric_id_search_does_not_crash(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["1", "abc"]):
            try:
                contact_crud.search_contacts(contacts)
            except Exception as e:
                self.fail(f"숫자가 아닌 ID 입력에 대해 예외가 발생하면 안 됩니다: {e}")

    def test_invalid_search_menu_choice_does_not_crash(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["9"]):
            try:
                contact_crud.search_contacts(contacts)
            except Exception as e:
                self.fail(f"잘못된 검색 메뉴 선택에 대해 예외가 발생하면 안 됩니다: {e}")


class TestUpdateSafety(SafetyTestBase):
    def test_update_nonexistent_id_does_not_crash_or_modify(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["999"]):
            contact_crud.update_contact(contacts)
        self.assertEqual(contacts[0]["name"], "김철수")  # 변경되지 않아야 함

    def test_update_non_numeric_id_does_not_crash(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["abc"]):
            try:
                contact_crud.update_contact(contacts)
            except Exception as e:
                self.fail(f"숫자가 아닌 ID 입력에 대해 예외가 발생하면 안 됩니다: {e}")

    def test_update_invalid_field_choice_cancels_safely(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["1", "9"]):
            contact_crud.update_contact(contacts)
        # 필드가 그대로인지 확인 (아무것도 바뀌지 않음)
        self.assertEqual(contacts[0]["phone"], "010-1111-2222")

    def test_update_name_to_empty_is_rejected(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["1", "1", ""]):
            contact_crud.update_contact(contacts)
        self.assertEqual(contacts[0]["name"], "김철수")  # 빈 이름으로 덮어써지면 안 됨


class TestDeleteSafety(SafetyTestBase):
    def test_delete_nonexistent_id_does_not_crash(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["999"]):
            contact_crud.delete_contact(contacts)
        self.assertEqual(len(contacts), 1)  # 그대로 남아있어야 함

    def test_delete_without_explicit_y_is_cancelled(self):
        """'y' (대소문자/공백 무관)가 아닌 입력(빈 값, 'n', 'yes' 등)은 삭제를 진행시키면 안 된다."""
        for answer in ["n", "", "yes", "no"]:
            with self.subTest(answer=answer):
                contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
                with patch("builtins.input", side_effect=["1", answer]):
                    contact_crud.delete_contact(contacts)
                self.assertEqual(len(contacts), 1, f"입력 '{answer}'에 삭제가 진행되면 안 됩니다.")

    def test_delete_accepts_y_regardless_of_case_and_whitespace(self):
        """'y', 'Y ', ' y' 등 대소문자/공백 변형은 모두 정상적으로 삭제를 진행시켜야 한다."""
        for answer in ["y", "Y", " y ", "Y "]:
            with self.subTest(answer=answer):
                contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
                with patch("builtins.input", side_effect=["1", answer]):
                    contact_crud.delete_contact(contacts)
                self.assertEqual(len(contacts), 0, f"입력 '{answer}'는 삭제로 처리되어야 합니다.")

    def test_delete_non_numeric_id_does_not_crash(self):
        contacts = [{"id": 1, "name": "김철수", "phone": "010-1111-2222", "email": "kim@test.com"}]
        with patch("builtins.input", side_effect=["abc"]):
            try:
                contact_crud.delete_contact(contacts)
            except Exception as e:
                self.fail(f"숫자가 아닌 ID 입력에 대해 예외가 발생하면 안 됩니다: {e}")
        self.assertEqual(len(contacts), 1)


class TestFileSafety(SafetyTestBase):
    def test_load_contacts_missing_file_returns_empty_list(self):
        self.assertFalse(os.path.exists(self.data_file))
        result = contact_crud.load_contacts()
        self.assertEqual(result, [])

    def test_load_contacts_corrupted_json_does_not_crash(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            f.write("{ 이건 올바른 JSON이 아님 ...")

        try:
            result = contact_crud.load_contacts()
        except Exception as e:
            self.fail(f"손상된 JSON 파일에 대해 예외가 발생하면 안 됩니다: {e}")
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
