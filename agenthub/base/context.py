
from contextvars import ContextVar
from contextlib import contextmanager

_current_company = ContextVar("current_company", default=None)


def get_current_company():
    return _current_company.get()


def set_current_company(company):
    return _current_company.set(company)


def reset_current_company(token):
    _current_company.reset(token)


@contextmanager
def company_context(company):
    token = set_current_company(company)
    try:
        yield
    finally:
        reset_current_company(token)
