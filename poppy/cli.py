from argparse import ArgumentParser

from . import fileio
from . import utils


def main():
    args = parse_args()
    if args.command != "init":
        fileio.set_tq_dir()
    args.func(args)


def parse_args():
    parser = ArgumentParser()

    commands = parser.add_subparsers(dest="command")

    commands.required = True

    # init parser
    init_parser = commands.add_parser("init")
    init_parser.set_defaults(func=init)

    # test parser
    put_parser = commands.add_parser("put")
    put_parser.add_argument("-m", "--message")
    put_parser.set_defaults(func=put)

    # read parser
    read_parser = commands.add_parser("read")
    read_parser.set_defaults(func=read)
    read_parser.add_argument("object")

    return parser.parse_args()


def init(args):
    fileio.init()


def put(args):
    oid = fileio.put(args.message)
    utils.cprint(oid, fileio.COLORS.blue)


def read(args):
    content, type_ = fileio.read_object(args.object)
    utils.cprint(type_, fileio.COLORS.green)
    print()
    utils.cprint(content, fileio.COLORS.blue)
