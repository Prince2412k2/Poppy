from argparse import ArgumentParser

from . import utils
from . import data


def main():
    args = parse_args()
    args.func(args)


def parse_args():
    parser = ArgumentParser()

    commands = parser.add_subparsers(dest="command")

    commands.required = True

    # init parser
    init_parser = commands.add_parser("init")
    init_parser.set_defaults(func=init)

    oid = data.get_oid

    # test parser
    put_parser = commands.add_parser("put")
    put_parser.add_argument("task", type=str, nargs="?")
    put_parser.set_defaults(func=put)

    # read parser
    read_parser = commands.add_parser("read")
    read_parser.set_defaults(func=read)
    read_parser.add_argument("object")

    # pop parser
    pop_parser = commands.add_parser("pop")
    pop_parser.set_defaults(func=pop)

    # log parser
    log_parser = commands.add_parser("log")
    log_parser.add_argument("oid", default="@", type=oid, nargs="?")
    log_parser.set_defaults(func=log)

    return parser.parse_args()


def init(args):
    data.init()


def put(args):
    oid = data.put(message=args.task)
    data.print(f"[blue]{oid}[/blue]")


def read(args):
    type_, content = data.read_object(args.object)
    utils.cprint(type_, data.COLORS.green)
    utils.cprint(content, data.COLORS.blue)


def pop():
    print("pop")


def log(args):
    data.log(args.oid)
