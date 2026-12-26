"""Try a scientific rule on small inputs first and explain the first failure.

A rule says that two ways of computing something must agree. Cases are tried in
order of size, so the first failure is the smallest one in the searched grid.
"""
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class Rule:
    name: str
    statement: str
    compute: Callable[[Any], tuple[Any, Any]]  # case -> (result, reference)
    explain: Callable[[Any, Any, Any], str]  # case, result, reference -> text
    rtol: float = 1e-9
    atol: float = 1e-12


@dataclass(frozen=True)
class CounterExample:
    rule: Rule
    case: Any
    result: Any
    reference: Any
    tried: int

    def __str__(self) -> str:
        return (
            f"Scientific rule broken: {self.rule.statement}\n"
            f"Smallest failing example in the searched grid (case {self.tried}):\n"
            f"{self.rule.explain(self.case, self.result, self.reference)}"
        )


def search(rule: Rule, cases: Iterable[Any]) -> tuple[CounterExample | None, int]:
    """Return the first counterexample, if any, and the number of cases tried."""
    tried = 0
    for case in cases:
        tried += 1
        result, reference = rule.compute(case)
        if not np.allclose(result, reference, rtol=rule.rtol, atol=rule.atol, equal_nan=True):
            return CounterExample(rule, case, result, reference, tried), tried
    return None, tried


def assert_rule(rule: Rule, cases: Iterable[Any]) -> None:
    found, tried = search(rule, cases)
    if found:
        raise AssertionError(str(found))
    if not tried:
        raise ValueError(f"no cases were given for rule {rule.name!r}")
    print(f"{rule.name}: held for all {tried} cases")
