"""
JSON 데이터 파싱 및 파일 저장 PoC
Python 표준 라이브러리 `json` 사용법 테스트
"""
import json

# 1. 문자열 -> 파이썬 객체 파싱 (json.loads)
json_string = '''
{
    "name": "Alice",
    "age": 30,
    "is_member": true,
    "skills": ["Python", "SQL", "Docker"],
    "address": {
        "city": "Seoul",
        "zipcode": "12345"
    },
    "score": null
}
'''

parsed_data = json.loads(json_string)
print("=== json.loads() 결과 ===")
print(parsed_data)
print(type(parsed_data))
print("name:", parsed_data["name"])
print("skills:", parsed_data["skills"])
print()

# 2. 파이썬 객체 -> JSON 문자열 (json.dumps)
python_obj = {
    "product": "Laptop",
    "price": 1500000,
    "tags": ["electronics", "sale"],
    "in_stock": False,
}

json_str_output = json.dumps(python_obj, ensure_ascii=False, indent=2)
print("=== json.dumps() 결과 ===")
print(json_str_output)
print()

# 3. 파이썬 객체 -> JSON 파일로 저장 (json.dump)
output_path = "output.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(python_obj, f, ensure_ascii=False, indent=2)
print(f"=== '{output_path}' 파일로 저장 완료 ===")
print()

# 4. JSON 파일 -> 파이썬 객체로 읽기 (json.load)
with open(output_path, "r", encoding="utf-8") as f:
    loaded_from_file = json.load(f)
print("=== 파일에서 다시 읽은 결과 (json.load) ===")
print(loaded_from_file)
print()

# 5. 검증: 저장했던 데이터와 파일에서 읽은 데이터가 같은지 확인
assert python_obj == loaded_from_file, "저장 전/후 데이터가 다릅니다!"
print("검증 완료: 저장 전/후 데이터 일치")
