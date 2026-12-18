# Student Management System

A beginner-friendly Python OOP project demonstrating inheritance, method overriding (polymorphism), custom exceptions, JSON/CSV persistence, and pytest.

## Requirements
- Python 3.9+
- pytest
- pytest-cov

## Setup
Open a terminal in this project folder and run:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python main.py
```

## Run tests

```bash
python -m pytest -v
```

## Check test coverage

```bash
python -m pytest --cov=. --cov-report=term-missing
```

The coverage command reports the measured coverage. Add tests if it is below the required 80% threshold.
