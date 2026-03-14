import sys

def main():
    print("Starter test.py file created successfully.")
    print("Usage: python test.py input.json output.json")

if __name__ == "__main__":
    main()
import os
import sys
import json


ENTITY_TYPES = [
    "MEDICINE",
    "PROBLEM",
    "PROCEDURE",
    "TEST",
    "VITAL_NAME",
    "IMMUNIZATION",
    "MEDICAL_DEVICE",
    "MENTAL_STATUS",
    "SDOH",
    "SOCIAL_HISTORY"
]

ASSERTION_TYPES = [
    "POSITIVE",
    "NEGATIVE",
    "UNCERTAIN"
]

TEMPORALITY_TYPES = [
    "CURRENT",
    "CLINICAL_HISTORY",
    "UPCOMING",
    "UNCERTAIN"
]

SUBJECT_TYPES = [
    "PATIENT",
    "FAMILY_MEMBER"
]


def get_empty_output(file_name):
    return {
        "file_name": file_name,
        "entity_type_error_rate": {
            "MEDICINE": 0.0,
            "PROBLEM": 0.0,
            "PROCEDURE": 0.0,
            "TEST": 0.0,
            "VITAL_NAME": 0.0,
            "IMMUNIZATION": 0.0,
            "MEDICAL_DEVICE": 0.0,
            "MENTAL_STATUS": 0.0,
            "SDOH": 0.0,
            "SOCIAL_HISTORY": 0.0
        },
        "assertion_error_rate": {
            "POSITIVE": 0.0,
            "NEGATIVE": 0.0,
            "UNCERTAIN": 0.0
        },
        "temporality_error_rate": {
            "CURRENT": 0.0,
            "CLINICAL_HISTORY": 0.0,
            "UPCOMING": 0.0,
            "UNCERTAIN": 0.0
        },
        "subject_error_rate": {
            "PATIENT": 0.0,
            "FAMILY_MEMBER": 0.0
        },
        "event_date_accuracy": 0.0,
        "attribute_completeness": 0.0
    }


def load_json_file(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json_file(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def find_entities(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        possible_keys = ["entities", "entity_list", "results", "data", "extractions"]
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                return data[key]

    return []


def has_any_field(entity, field_names):
    for field_name in field_names:
        if field_name in entity and entity[field_name] not in [None, "", [], {}]:
            return 1
    return 0


def calculate_attribute_completeness(entities):
    if not entities:
        return 0.0

    total_score = 0.0
    valid_entity_count = 0

    for entity in entities:
        if not isinstance(entity, dict):
            continue

        present_fields = 0
        total_expected_fields = 6

        present_fields += has_any_field(entity, ["text", "mention", "entity_text", "name", "value"])
        present_fields += has_any_field(entity, ["entity_type", "type", "label", "category"])
        present_fields += has_any_field(entity, ["assertion", "status", "polarity"])
        present_fields += has_any_field(entity, ["temporality", "time", "time_context"])
        present_fields += has_any_field(entity, ["subject", "experiencer"])
        present_fields += has_any_field(entity, ["event_date", "date", "dos", "service_date"])

        total_score += present_fields / total_expected_fields
        valid_entity_count += 1

    if valid_entity_count == 0:
        return 0.0

    return round(total_score / valid_entity_count, 4)


def evaluate_entities(input_json_path):
    data = load_json_file(input_json_path)
    entities = find_entities(data)

    output = get_empty_output(os.path.basename(input_json_path))

    output["attribute_completeness"] = calculate_attribute_completeness(entities)

    return output


def process_single_file(input_json_path, output_json_path):
    result = evaluate_entities(input_json_path)

    output_folder = os.path.dirname(output_json_path)
    if output_folder:
        os.makedirs(output_folder, exist_ok=True)

    save_json_file(output_json_path, result)
    print(f"Generated: {output_json_path}")


def process_all_files():
    test_data_dir = "test_data"
    output_dir = "output"

    os.makedirs(output_dir, exist_ok=True)

    found_any = False

    for root, _, files in os.walk(test_data_dir):
        for file_name in files:
            if file_name.endswith(".json"):
                found_any = True
                input_json_path = os.path.join(root, file_name)
                output_json_path = os.path.join(output_dir, file_name)
                process_single_file(input_json_path, output_json_path)

    if not found_any:
        print("No JSON files found inside test_data/")


def main():
    if len(sys.argv) == 3:
        input_json_path = sys.argv[1]
        output_json_path = sys.argv[2]
        process_single_file(input_json_path, output_json_path)
    else:
        process_all_files()


if __name__ == "__main__":
    main()  
