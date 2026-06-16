import json


def get_content_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        event = json.load(f)
    return event
