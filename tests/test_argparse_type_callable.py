# SPDX-License-Identifier: MIT
# Copyright 2026 The Board of Trustees of the Leland Stanford Junior University

"""``add_argument`` rejects a ``type`` that is not callable.

Up to Python 3.13 a ``typing.Union`` such as ``Optional[int]`` is callable, so it went through.
Since 3.14 it is not, and building the parser for any optional field raised ``TypeError``.

A field's type hint is only there for the help text: before parsing, draccus sets every
action's type to ``str``.
"""

import sys
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union

import pytest

import draccus
from tests.testutils import TestSetup


@dataclass
class Inner:
    rate: Optional[float] = None


@dataclass
class Config(TestSetup):
    seed: Optional[int] = None
    name: Optional[str] = None
    either: Union[int, str] = 1
    sizes: Optional[List[int]] = None
    table: Optional[Dict[str, int]] = None
    pair: Optional[Tuple[int, str]] = None
    plain: int = 0
    words: List[str] = field(default_factory=list)
    inner: Inner = field(default_factory=Inner)


def test_the_help_text_still_names_the_type_of_an_optional_field():
    help_text = Config.get_help_text()
    assert "--seed [int]" in help_text
    assert "--name [str]" in help_text
    assert "--either int|str" in help_text
    assert "--sizes [list[int]]" in help_text
    assert "--table [dict[str,int]]" in help_text
    assert "--inner.rate [float]" in help_text


def test_optional_and_union_fields_parse():
    config = draccus.parse(
        config_class=Config,
        args=[
            "--seed", "3", "--name", "bob", "--either", "x", "--sizes", "[1, 2]",
            "--table", "{a: 1}", "--pair", "[4, y]", "--plain", "5", "--words", "[u, v]",
            "--inner.rate", "0.5",
        ],
    )  # fmt: skip
    assert config == Config(
        seed=3,
        name="bob",
        either="x",
        sizes=[1, 2],
        table={"a": 1},
        pair=(4, "y"),
        plain=5,
        words=["u", "v"],
        inner=Inner(rate=0.5),
    )


def test_optional_fields_keep_their_defaults():
    assert draccus.parse(config_class=Config, args=[]) == Config()


@pytest.mark.skipif(sys.version_info < (3, 10), reason="`X | None` needs Python 3.10")
def test_a_field_written_as_x_or_none_parses():
    @dataclass
    class WithBar:
        seed: int | None = None
        either: int | str = 1

    assert draccus.parse(config_class=WithBar, args=[]) == WithBar()
    assert draccus.parse(config_class=WithBar, args=["--seed", "3", "--either", "x"]) == WithBar(3, "x")
