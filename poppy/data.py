from typing import Tuple, Optional
from rich.console import Console
from rich import print
import os
from pathlib import Path
import hashlib
import string

from . import utils

COLORS = utils.get_colors()
POPPY_DIR = Path("./.poppy")
console = Console()


def set_tq_dir():
    """recursively finds POPPY_DIR till $HOME dir"""
    global POPPY_DIR
    cwd = os.path.expanduser(os.getcwd())
    while True:
        items = os.listdir(cwd)
        if ".poppy" in items and os.path.isdir(os.path.join(cwd, ".poppy")):
            POPPY_DIR = Path(os.path.join(cwd, ".poppy"))
            return
        cwd = os.path.dirname(cwd)

        if cwd == os.path.expanduser("~"):
            break
    print(
        "[yellow]Couldn't find '.poppy' dir please initialize it with [bold]'poppy init'[/bold][/yellow]"
    )


set_tq_dir()


def init():
    """initializes POPPY_DIR at CWD"""
    if POPPY_DIR.exists():
        print("[yellow]poppy is already initialized in this repo[yellow]")
        return 0
    os.makedirs(POPPY_DIR / "objects", exist_ok=True)
    os.makedirs(POPPY_DIR / "refs", exist_ok=True)
    update_ref("HEAD", utils.RefValue(symbolic=True, value="refs/main"))
    print("[bold green]poppy initialized[/bold green]")


def update_ref(ref, value, deref=True):
    global POPPY_DIR
    ref = _get_ref_internal(ref, deref)[0]
    if not value.value:
        raise ValueError
    if value.symbolic:
        value = f"ref: {value.value}"
    else:
        value = value.value
    ref_path = f"{POPPY_DIR}/{ref}"
    with open(ref_path, "w") as f:
        f.write(value)


def _get_ref_internal(ref: str, deref) -> tuple[str, utils.RefValue]:
    ref_path = f"{POPPY_DIR}/{ref}"
    value = None
    if os.path.isfile(ref_path):
        with open(ref_path) as f:
            value = f.read().strip()
    symbolic = bool(value) and value.startswith("ref:")
    if symbolic and value:
        value = value.split(":", 1)[1].strip()
        if deref:
            return _get_ref_internal(value, deref=True)
    return ref, utils.RefValue(symbolic=symbolic, value=value)


def get_ref(ref, deref=True) -> utils.RefValue:
    return _get_ref_internal(ref, deref)[1]


def get_oid(name):
    if name == "@":
        name = "HEAD"
    refs_to_try = [
        f"{name}",
        f"refs/{name}",
    ]
    for ref in refs_to_try:
        if get_ref(ref, deref=False).value:
            return get_ref(ref).value
    is_hex = all(c in string.hexdigits for c in name)
    if len(name) == 40 and is_hex:
        return name
    raise ValueError(f"Unknown name {name}")


def write_object(message: str, type_="task"):
    oid = hashlib.sha1(message.encode()).hexdigest()
    with open(POPPY_DIR / "objects" / oid, "wb") as f:
        f.write(type_.encode() + b"\x00" + message.encode())
    return oid


def read_object(oid: str, expected=None) -> Tuple[str, str]:
    """->(type_,content)"""
    if not oid:
        raise ValueError("oid is None. Cannot read object without a valid oid.")
    with open(POPPY_DIR / "objects" / oid, "rb") as f:
        data = f.read()
    type_, _, content = data.partition(b"\x00")
    type_ = type_.decode()
    if expected is not None and expected != type_:
        try:
            raise ValueError(f"{expected=}, got={type_}")
        except Exception:
            console.print_exception()
    return type_, content.decode()


def write_message(message: Optional[str]) -> str:
    if not POPPY_DIR:
        raise ValueError
    if not message:
        message = utils.open_editor()
    oid = write_object(message)
    return oid


def put(message: Optional[str], status="pending"):
    node = f"status {status}\n"

    head = get_ref("HEAD").value
    head = head if head else "none"
    node += f"parent {head}\n"
    message_oid = write_message(message)
    node += f"task {message_oid}\n"

    oid = write_object(node, "node")
    update_ref("HEAD", utils.RefValue(symbolic=False, value=oid))
    return oid


def get_node(oid):
    _type, content = read_object(oid, "node")
    if _type != "node":
        raise ValueError
    contents = content.splitlines()
    status = contents[0].split()[1]
    parent = contents[1].split()[1]
    task = contents[2].split()[1]
    parent = parent if parent != "none" else None
    return utils.Nodes(status, parent, task)


def walk_nodes(oid):
    current_node = get_node(oid)
    while current_node.parent:
        yield current_node
        current_node = get_node(current_node.parent)
    yield current_node


def log(oid):
    for i in walk_nodes(oid):
        print(i)


def commit(task):
    commit = f"tree {write_object(task)}\n"
    head = get_ref("HEAD").value
    if head:
        commit += f"parent {head}\n"

    oid = write_object(commit, "node")
    update_ref("HEAD", utils.RefValue(symbolic=False, value=oid))
    return oid
