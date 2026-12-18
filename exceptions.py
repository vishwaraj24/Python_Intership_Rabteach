class StudentError(Exception):
    """Base exception for student management errors."""


class InvalidStudentError(StudentError):
    """Raised when student details are invalid."""


class StudentNotFoundError(StudentError):
    """Raised when a requested student does not exist."""
