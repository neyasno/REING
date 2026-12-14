"""Exceptions used by t."""


class InvalidTaskfile(Exception):
    """Raised when the path to a task file already exists as a directory."""
    def __init__(self, path):
        super().__init__()
        self.path = path

class AmbiguousPrefix(Exception):
    """Raised when trying to use a prefix that could identify multiple tasks."""
    def __init__(self, prefix):
        super().__init__()
        self.prefix = prefix

class UnknownPrefix(Exception):
    """Raised when trying to use a prefix that does not match any tasks."""
    def __init__(self, prefix):
        super().__init__()
        self.prefix = prefix

class BadFile(Exception):
    """Raised when something else goes wrong trying to work with the task file."""
    def __init__(self, path, problem):
        super().__init__()
        self.path = path
        self.problem = problem

class InvalidPattern(Exception):
    """Raised when the pattern of an s/find/replace/ edit is not a valid regex."""
    def __init__(self, pattern, problem):
        super().__init__()
        self.pattern = pattern
        self.problem = problem
