"""
연락처 CRUD 콘솔 애플리케이션
JSON 파일(contacts.json)을 데이터 저장소로 사용한다.

데이터 구조 예시:
{
    "id": 1,
    "name": "홍길동",
    "phone": "010-1234-5678",
    "email": "hong@example.com"
}
"""
import json
import os

DATA_FILE = "contacts.json"


# ----------------------------
# 파일 입출력 (json_poc.py의 load/dump 패턴 재사용)
# ----------------------------
def load_contacts():
    """JSON 파일에서 연락처 목록을 읽어온다. 파일이 없거나 손상된 경우 빈 리스트를 반환."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            print(f"경고: '{DATA_FILE}' 파일이 손상되어 읽을 수 없습니다. 빈 목록으로 시작합니다.")
            return []


def save_contacts(contacts):
    """연락처 목록을 JSON 파일에 저장한다."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(contacts, f, ensure_ascii=False, indent=2)


def next_id(contacts):
    """기존 ID 중 최댓값 + 1을 반환한다. 데이터가 없으면 1부터 시작."""
    if not contacts:
        return 1
    return max(c["id"] for c in contacts) + 1


# ----------------------------
# Create
# ----------------------------
def create_contact(contacts):
    print("\n--- 새 연락처 추가 ---")
    name = input("이름: ").strip()
    if not name:
        print("이름은 비워둘 수 없습니다. 취소합니다.")
        return

    phone = input("전화번호: ").strip()
    email = input("이메일: ").strip()

    contact = {
        "id": next_id(contacts),
        "name": name,
        "phone": phone,
        "email": email,
    }
    contacts.append(contact)
    save_contacts(contacts)
    print(f"저장 완료 (id={contact['id']})")


# ----------------------------
# Read
# ----------------------------
def print_contact(contact):
    print(f"  id={contact['id']:<4} name={contact['name']:<10} phone={contact['phone']:<15} email={contact['email']}")


def list_all_contacts(contacts):
    print("\n--- 전체 연락처 목록 ---")
    if not contacts:
        print("  저장된 연락처가 없습니다.")
        return
    for c in contacts:
        print_contact(c)


def find_by_id(contacts, contact_id):
    for c in contacts:
        if c["id"] == contact_id:
            return c
    return None


def search_contacts(contacts):
    print("\n--- 연락처 검색 ---")
    print("1. ID로 검색")
    print("2. 이름으로 검색 (부분 일치)")
    choice = input("검색 방식 선택: ").strip()

    if choice == "1":
        raw_id = input("검색할 ID: ").strip()
        if not raw_id.isdigit():
            print("ID는 숫자로 입력해주세요.")
            return
        result = find_by_id(contacts, int(raw_id))
        if result:
            print_contact(result)
        else:
            print("해당 ID의 연락처가 없습니다.")
    elif choice == "2":
        keyword = input("검색할 이름: ").strip()
        results = [c for c in contacts if keyword.lower() in c["name"].lower()]
        if results:
            for c in results:
                print_contact(c)
        else:
            print("일치하는 연락처가 없습니다.")
    else:
        print("잘못된 선택입니다.")


# ----------------------------
# Update
# ----------------------------
def update_contact(contacts):
    print("\n--- 연락처 수정 ---")
    raw_id = input("수정할 연락처 ID: ").strip()
    if not raw_id.isdigit():
        print("ID는 숫자로 입력해주세요.")
        return

    contact = find_by_id(contacts, int(raw_id))
    if not contact:
        print("해당 ID의 연락처가 없습니다.")
        return

    print("현재 값:")
    print_contact(contact)

    print("\n수정할 필드를 선택하세요.")
    print("1. 이름")
    print("2. 전화번호")
    print("3. 이메일")
    field_choice = input("선택: ").strip()

    field_map = {"1": "name", "2": "phone", "3": "email"}
    field = field_map.get(field_choice)
    if not field:
        print("잘못된 선택입니다. 취소합니다.")
        return

    new_value = input(f"새 {field} 값: ").strip()
    if field == "name" and not new_value:
        print("이름은 비워둘 수 없습니다. 취소합니다.")
        return

    contact[field] = new_value
    save_contacts(contacts)
    print("수정 완료:")
    print_contact(contact)


# ----------------------------
# Delete
# ----------------------------
def delete_contact(contacts):
    print("\n--- 연락처 삭제 ---")
    raw_id = input("삭제할 연락처 ID: ").strip()
    if not raw_id.isdigit():
        print("ID는 숫자로 입력해주세요.")
        return

    contact = find_by_id(contacts, int(raw_id))
    if not contact:
        print("해당 ID의 연락처가 없습니다.")
        return

    print("삭제 대상:")
    print_contact(contact)
    confirm = input("정말 삭제하시겠습니까? (y/n): ").strip().lower()
    if confirm != "y":
        print("삭제를 취소했습니다.")
        return

    contacts.remove(contact)
    save_contacts(contacts)
    print("삭제 완료")


# ----------------------------
# 메인 메뉴
# ----------------------------
def print_menu():
    print("\n===== 연락처 관리 =====")
    print("1. Create - 연락처 추가")
    print("2. Read   - 전체 목록 보기")
    print("3. Search - ID/이름으로 검색")
    print("4. Update - 연락처 수정")
    print("5. Delete - 연락처 삭제")
    print("6. Exit   - 종료")


def main():
    contacts = load_contacts()

    while True:
        print_menu()
        choice = input("메뉴 선택: ").strip()

        if choice == "1":
            create_contact(contacts)
        elif choice == "2":
            list_all_contacts(contacts)
        elif choice == "3":
            search_contacts(contacts)
        elif choice == "4":
            update_contact(contacts)
        elif choice == "5":
            delete_contact(contacts)
        elif choice == "6":
            print("프로그램을 종료합니다.")
            break
        else:
            print("잘못된 메뉴 선택입니다. 다시 입력해주세요.")


if __name__ == "__main__":
    main()
