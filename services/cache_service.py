from utils.helpers import load_json, save_json


def read_cache(path):
    return load_json(path)


def write_cache(path, data):
    save_json(path, data)