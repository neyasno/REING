"""Task logic: the TaskDict of one list and the shortest unique ID prefixes."""

import re

from t_core import storage
from t_core.errors import AmbiguousPrefix, InvalidPattern, UnknownPrefix


def _prefixes(ids):
    """Return a mapping of ids to prefixes in O(n) time.

    Each prefix will be the shortest possible substring of the ID that
    can uniquely identify it among the given group of IDs.

    If an ID of one task is entirely a substring of another task's ID, the
    entire ID will be the prefix.
    """
    ps = {}
    for tid in ids:
        id_len = len(tid)
        for i in range(1, id_len+1):
            # identifies an empty prefix slot, or a singular collision
            prefix = tid[:i]
            if (prefix not in ps) or (ps[prefix] and prefix != ps[prefix]):
                break
        if prefix in ps:
            # if there is a collision
            other_id = ps[prefix]
            for j in range(i, id_len+1):
                if other_id[:j] == tid[:j]:
                    ps[tid[:j]] = ''
                else:
                    ps[other_id[:j]] = other_id
                    ps[tid[:j]] = tid
                    break
            else:
                ps[other_id[:id_len+1]] = other_id
                ps[tid] = tid
        else:
            # no collision, can safely add
            ps[prefix] = tid
    ps = dict(zip(ps.values(), ps.keys()))
    if '' in ps:
        del ps['']
    return ps


class TaskDict:
    """A set of tasks, both finished and unfinished, for a given list.

    The list's files are read from disk when the TaskDict is initialized. They
    can be written back out to disk with the write() function.

    """
    def __init__(self, taskdir='.', name='tasks'):
        """Initialize by reading the task files, if they exist."""
        self.name = name
        self.taskdir = taskdir
        self.paths = storage.task_file_paths(taskdir, name)
        self.tasks = storage.read_tasks(self.paths['tasks'])
        self.done = storage.read_tasks(self.paths['done'])

    def __getitem__(self, prefix):
        """Return the unfinished task with the given prefix.

        If more than one task matches the prefix an AmbiguousPrefix exception
        will be raised, unless the prefix is the entire ID of one task.

        If no tasks match the prefix an UnknownPrefix exception will be raised.

        """
        matched = [tid for tid in self.tasks if tid.startswith(prefix)]
        if len(matched) == 1:
            return self.tasks[matched[0]]
        if not matched:
            raise UnknownPrefix(prefix)
        if prefix in matched:
            return self.tasks[prefix]
        raise AmbiguousPrefix(prefix)

    def add_task(self, text):
        """Add a new, unfinished task with the given summary text; return its id."""
        task_id = storage.task_id(text)
        self.tasks[task_id] = {'id': task_id, 'text': text}
        return task_id

    def prefixes(self):
        """Return {id: shortest unique prefix} for the unfinished tasks."""
        return _prefixes(self.tasks)

    def edit_task(self, prefix, text):
        """Edit the task with the given prefix.

        If more than one task matches the prefix an AmbiguousPrefix exception
        will be raised, unless the prefix is the entire ID of one task.

        If no tasks match the prefix an UnknownPrefix exception will be raised.

        """
        task = self[prefix]
        if text.startswith('s/') or text.startswith('/'):
            text = re.sub('^s?/', '', text).rstrip('/')
            find, _, repl = text.partition('/')
            try:
                text = re.sub(find, repl, task['text'])
            except re.error as e:
                raise InvalidPattern(find, str(e)) from e

        task['text'] = text
        task['id'] = storage.task_id(text)

    def finish_task(self, prefix):
        """Mark the task with the given prefix as finished.

        If more than one task matches the prefix an AmbiguousPrefix exception
        will be raised, if no tasks match it an UnknownPrefix exception will
        be raised.

        """
        task = self.tasks.pop(self[prefix]['id'])
        self.done[task['id']] = task

    def remove_task(self, prefix):
        """Remove the task from tasks list.

        If more than one task matches the prefix an AmbiguousPrefix exception
        will be raised, if no tasks match it an UnknownPrefix exception will
        be raised.

        """
        self.tasks.pop(self[prefix]['id'])


    def lines(self, kind='tasks', verbose=False, quiet=False, grep=''):
        """Return the formatted lines of the unfinished (or done) tasks."""
        tasks = getattr(self, kind)
        if verbose:
            labels = {task_id: task_id for task_id in tasks}
        else:
            labels = _prefixes(tasks)

        plen = max(map(len, labels.values())) if labels else 0
        lines = []
        for task_id, task in sorted(tasks.items()):
            if grep.lower() in task['text'].lower():
                p = f'{labels[task_id].ljust(plen)} - ' if not quiet else ''
                lines.append(p + task['text'])
        return lines

    def write(self, delete_if_empty=False):
        """Flush the finished and unfinished tasks to the files on disk."""
        self.paths = storage.task_file_paths(self.taskdir, self.name)
        storage.write_tasks(self.paths['tasks'], self.tasks, delete_if_empty)
        storage.write_tasks(self.paths['done'], self.done, delete_if_empty)
