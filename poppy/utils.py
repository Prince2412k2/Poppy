from collections import namedtuple
from functools import cache
import tempfile
import subprocess
import os

RefValue = namedtuple("RefValue", ["symbolic", "value"])
Nodes = namedtuple("Nodes", ["status", "parent", "task"])


@cache
def get_colors():
    """Options : red, green, yellow, blue, magenta, cyan, white"""
    Colors = namedtuple(
        "Colors", ["red", "green", "yellow", "blue", "magenta", "cyan", "white", "end"]
    )
    return Colors(
        "\033[91m",
        "\033[92m",
        "\033[93m",
        "\033[94m",
        "\033[95m",
        "\033[96m",
        "\033[97m",
        "\033[0m",
    )


def cprint(content: str, color):
    print(color, end="")
    print(f"{content}\033[0m")


def open_editor():
    with tempfile.NamedTemporaryFile(suffix=".tmp", mode="r+", delete=False) as tf:
        temp_path = tf.name

    editor = os.environ.get("EDITOR", "nano")
    subprocess.run([editor, temp_path])
    with open(temp_path, "r") as f:
        content = f.read()
    os.remove(temp_path)
    return content
