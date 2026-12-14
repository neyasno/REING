#!/usr/bin/env python

"""t is for people that want do things, not organize their tasks."""

import argparse
import sys

from t_core.errors import (AmbiguousPrefix, BadFile, InvalidPattern,
                           InvalidTaskfile, UnknownPrefix)
from t_core.tasks import TaskDict


def _die(message):
    sys.stderr.write(f'error: {message}\n')
    sys.exit(1)

def _build_parser():
    """Return a parser for the command-line interface."""
    parser = argparse.ArgumentParser(
        usage="%(prog)s [-t DIR] [-l LIST] [options] [TEXT]")
    parser.add_argument("text", nargs="*", help=argparse.SUPPRESS)

    actions = parser.add_argument_group("Actions",
        "If no actions are specified the TEXT will be added as a new task.")
    actions.add_argument("-e", "--edit", dest="edit", default="",
                         help="edit TASK to contain TEXT", metavar="TASK")
    actions.add_argument("-f", "--finish", dest="finish",
                         help="mark TASK as finished", metavar="TASK")
    actions.add_argument("-r", "--remove", dest="remove",
                         help="Remove TASK from list", metavar="TASK")

    config = parser.add_argument_group("Configuration Options")
    config.add_argument("-l", "--list", dest="name", default="tasks",
                        help="work on LIST", metavar="LIST")
    config.add_argument("-t", "--task-dir", dest="taskdir", default="",
                        help="work on the lists in DIR", metavar="DIR")
    config.add_argument("-d", "--delete-if-empty",
                        action="store_true", dest="delete", default=False,
                        help="delete the task file if it becomes empty")

    output = parser.add_argument_group("Output Options")
    output.add_argument("-g", "--grep", dest="grep", default='',
                        help="print only tasks that contain WORD", metavar="WORD")
    output.add_argument("-v", "--verbose",
                        action="store_true", dest="verbose", default=False,
                        help="print more detailed output (full task ids, etc)")
    output.add_argument("-q", "--quiet",
                        action="store_true", dest="quiet", default=False,
                        help="print less detailed output (no task ids, etc)")
    output.add_argument("--done",
                        action="store_true", dest="done", default=False,
                        help="list done tasks instead of unfinished ones")

    return parser


def _finish(td, options):
    td.finish_task(options.finish)

def _remove(td, options):
    td.remove_task(options.remove)

def _edit(td, options):
    td.edit_task(options.edit, options.text)

def _add(td, options):
    task_id = td.add_task(options.text)
    if not options.quiet:
        print(task_id if options.verbose else td.prefixes()[task_id])

# Commands that change the list, in order of precedence: (option, function).
# When none of the options is given, the tasks are listed.
_COMMANDS = (('finish', _finish), ('remove', _remove),
             ('edit', _edit), ('text', _add))

_ERRORS = {
    AmbiguousPrefix: lambda e: f'the ID "{e.prefix}" matches more than one task',
    UnknownPrefix: lambda e: f'the ID "{e.prefix}" does not match any task',
    BadFile: lambda e: f'{e.problem} - {e.path}',
    InvalidTaskfile: lambda e: f'{e.path} is a directory, not a task file',
    InvalidPattern: lambda e: f'invalid pattern "{e.pattern}": {e.problem}',
}


def _run(td, options):
    """Run the command selected by the options."""
    for option, command in _COMMANDS:
        if getattr(options, option):
            command(td, options)
            td.write(options.delete)
            return
    kind = 'done' if options.done else 'tasks'
    for line in td.lines(kind, options.verbose, options.quiet, options.grep):
        print(line)

def _main():
    """Run the command-line interface."""
    options = _build_parser().parse_intermixed_args()
    options.text = ' '.join(options.text).strip()

    if '\n' in options.text:
        _die('task text cannot contain newlines')

    try:
        td = TaskDict(taskdir=options.taskdir, name=options.name)
        _run(td, options)
    except (AmbiguousPrefix, UnknownPrefix, BadFile,
            InvalidTaskfile, InvalidPattern) as e:
        _die(_ERRORS[type(e)](e))


if __name__ == '__main__':
    _main()
