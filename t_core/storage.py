"""Task files: paths, the text format and reading / writing."""

import hashlib
import locale
import os
from operator import itemgetter

from t_core.errors import BadFile, InvalidTaskfile


def task_id(text):
    """Return a hash of the given text for use as an id.

    SHA1 is used only to build IDs, not for security (usedforsecurity=False).

    """
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()

def task_from_taskline(taskline):
    """Parse a taskline (from a task file) and return a task.

    A taskline should be in the format:

        summary text ... | meta1:meta1_value,meta2:meta2_value,...

    The task returned will be a dictionary such as:

        { 'id': <hash id>,
          'text': <summary text>,
           ... other metadata ... }

    A taskline can also consist of only summary text, in which case the id
    and other metadata will be generated when the line is read.  This is
    supported to enable editing of the taskfile with a simple text editor.
    If the part after the last '|' is not valid metadata, the whole line is
    the summary text.
    """
    if taskline.strip().startswith('#'):
        return None
    if '|' in taskline:
        text, _, meta = taskline.rpartition('|')
        pieces = [piece.split(':', 1) for piece in meta.strip().split(',')]
        if all(len(piece) == 2 for piece in pieces):
            task = {label.strip(): data.strip() for label, data in pieces}
            task['text'] = text.strip()
            task.setdefault('id', task_id(task['text']))
            return task
    # No (valid) metadata: the whole line is the task text.
    text = taskline.strip()
    return {'id': task_id(text), 'text': text}

def tasklines_from_tasks(tasks):
    """Parse a list of tasks into tasklines suitable for writing."""

    tasklines = []

    for task in tasks:
        meta = [m for m in task.items() if m[0] != 'text']
        meta_str = ', '.join(f'{label}:{value}' for label, value in meta)
        tasklines.append(f"{task['text']} | {meta_str}\n")

    return tasklines

def task_file_paths(taskdir, name):
    """Return {'tasks': path, 'done': path} for the list `name` in `taskdir`."""
    paths = {}
    for kind, filename in (('tasks', name), ('done', f'.{name}.done')):
        path = os.path.join(os.path.expanduser(taskdir), filename)
        if os.path.isdir(path):
            raise InvalidTaskfile(path)
        paths[kind] = path
    return paths

def _read_lines(path):
    """Return the lines of a task file.

    Task files are UTF-8. Files written by t 1.x used the system encoding
    (for example cp1251 on Windows); they are still read and are saved as
    UTF-8 the next time the list changes (see ADR-003).
    """
    try:
        with open(path, 'r', encoding='utf-8') as tfile:
            return tfile.readlines()
    except UnicodeDecodeError:
        legacy = locale.getpreferredencoding(False)
        with open(path, 'r', encoding=legacy, errors='replace') as tfile:
            return tfile.readlines()

def read_tasks(path):
    """Return {id: task} for the task file at `path` ({} if it does not exist)."""
    tasks = {}
    if os.path.exists(path):
        try:
            tls = [tl.strip() for tl in _read_lines(path) if tl]
            for task in map(task_from_taskline, tls):
                if task is not None:
                    tasks[task['id']] = task
        except OSError as e:
            raise BadFile(path, e.strerror) from e
    return tasks

def write_tasks(path, tasks, delete_if_empty=False):
    """Write the tasks (a dict of id -> task) to the file at `path`."""
    tasks = sorted(tasks.values(), key=itemgetter('id'))
    if tasks or not delete_if_empty:
        try:
            with open(path, 'w', encoding='utf-8') as tfile:
                for taskline in tasklines_from_tasks(tasks):
                    tfile.write(taskline)
        except OSError as e:
            raise BadFile(path, e.strerror) from e

    elif not tasks and os.path.isfile(path):
        os.remove(path)
