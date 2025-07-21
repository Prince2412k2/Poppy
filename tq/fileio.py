import os
from typing import Optional
import hashlib


from . import utils

COLORS = utils.get_colors()
global TQ_DIR


def set_tq_dir():
    global TQ_DIR
    cwd = os.path.expanduser(os.getcwd())
    while True:
        items = os.listdir(cwd)
        if ".tq" in items and os.path.isdir(os.path.join(cwd, ".tq")):
            TQ_DIR = os.path.join(cwd, ".tq")
            return
        cwd = os.path.dirname(cwd)

        if cwd == os.path.expanduser("~"):
            break
    utils.cprint(
        "Couldn't find '.tq' dir please initialize it with 'tq init'", COLORS.red
    )
    exit(1)


def init():
    if os.path.exists("./.tq"):
        utils.cprint("tq is already initialized in this repo", COLORS.yellow)
        return 0
    os.makedirs(".tq/objects", exist_ok=True)
    os.makedirs(".tq/refs", exist_ok=True)
    set_tq_dir()
    update_ref("HEAD", utils.RefValue(symbolic=True, value="refs/heads/main"))


def hash_object(content: str, _type="blob"):
    obj = _type.encode() + b"\x00" + content.encode()
    oid = hashlib.sha1(obj).hexdigest()

    with open(os.path.join(TQ_DIR, "objects", oid), "wb") as f:
        f.write(obj)
    return oid


def write_object(message: Optional[str]):
    if not TQ_DIR:
        raise ValueError
    if not message:
        message = utils.open_editor()
    oid = hash_object(message)
    return oid


def read_object(oid):
    with open(os.path.join(TQ_DIR, "objects", oid), "rb") as f:
        data = f.read()
    type_, _, content = data.partition(b"\x00")
    type_ = type_.decode()
    return content.decode(), type_


def put(message: Optional[str]):
    commit = ""
    head = get_ref("HEAD").value
    if head:
        commit += f"parent: {head}\n"
    commit += "\n"
    message_oid = write_object(message)
    commit += f"blob: {message_oid}\n"

    oid = hash_object(commit, "commit")
    update_ref("HEAD", utils.RefValue(symbolic=False, value=oid))
    return oid


def update_ref(ref, value, deref=True):
    ref = _get_ref_internal(ref, deref)[0]
    if not value.value:
        raise ValueError
    if value.symbolic:
        value = f"ref: {value.value}"
    else:
        value = value.value
    ref_path = f"{TQ_DIR}/{ref}"
    os.makedirs(os.path.dirname(ref_path), exist_ok=True)
    print(ref_path)
    with open(ref_path, "w") as f:
        f.write(value)


def get_ref(ref, deref=True):
    return _get_ref_internal(ref, deref)[1]


def _get_ref_internal(ref, deref):
    ref_path = f"{TQ_DIR}/{ref}"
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
