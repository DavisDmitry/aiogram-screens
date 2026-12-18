"""HTML-safe formatting of message text."""

from dataclasses import dataclass

import pytest

from aiogram_screens.formatters import HtmlFormatter


@dataclass
class User:
    name: str


class Shape:
    def __str__(self) -> str:
        return "<shape>"


class Square(Shape):
    pass


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("<b>", "&lt;b&gt;"),
        ("a & b", "a &amp; b"),
        ("<script>alert(1)</script>", "&lt;script&gt;alert(1)&lt;/script&gt;"),
        ("quotes ' and \"", "quotes ' and \""),
        ("&lt;", "&amp;lt;"),
        (42, "42"),
        (None, "None"),
        (True, "True"),
    ],
)
def test_values_are_escaped(value: object, expected: str) -> None:
    assert HtmlFormatter().format("{0}", value) == expected


def test_keyword_values_are_escaped() -> None:
    assert HtmlFormatter().format("{name}", name="<b>") == "&lt;b&gt;"


def test_attribute_and_index_access() -> None:
    formatter = HtmlFormatter()
    assert formatter.format("{user.name}", user=User("<b>")) == "&lt;b&gt;"
    assert formatter.format("{items[0]}", items=["<b>"]) == "&lt;b&gt;"


def test_template_tags_are_kept() -> None:
    result = HtmlFormatter().format("<b>{name}</b>", name="</b><script>")
    assert result == "<b>&lt;/b&gt;&lt;script&gt;</b>"


def test_escaped_braces() -> None:
    assert HtmlFormatter().format("{{name}}") == "{name}"


def test_auto_numbering() -> None:
    assert HtmlFormatter().format("{} {}", "<a>", "&") == "&lt;a&gt; &amp;"


def test_repeated_field() -> None:
    assert HtmlFormatter().format("{0}{0}", "<a>") == "&lt;a&gt;&lt;a&gt;"


def test_missing_keyword_raises() -> None:
    with pytest.raises(KeyError):
        HtmlFormatter().format("{missing}")


def test_escape() -> None:
    assert HtmlFormatter.escape("<&>") == "&lt;&amp;&gt;"
    assert HtmlFormatter.escape(1) == "1"


def test_no_escape() -> None:
    formatter = HtmlFormatter(no_escape={"raw"})
    assert formatter.format("{raw}", raw="<b>") == "<b>"
    assert formatter.format("{other}", other="<b>") == "&lt;b&gt;"


def test_no_escape_accepts_a_single_name() -> None:
    assert HtmlFormatter(no_escape="raw").format("{raw}", raw="<b>") == "<b>"


def test_no_escape_uses_top_level_field_name() -> None:
    formatter = HtmlFormatter(no_escape={"user"})
    assert formatter.format("{user.name}", user=User("<b>")) == "<b>"


def test_no_escape_does_not_apply_to_positional_fields() -> None:
    formatter = HtmlFormatter(no_escape={"0"})
    assert formatter.format("{0}", "<b>") == "&lt;b&gt;"


def test_no_escape_disables_type_transformer() -> None:
    formatter = HtmlFormatter(
        no_escape={"x"},
        type_transformers=[(int, lambda value: "<i>")],
    )
    assert formatter.format("{x}", x=1) == "1"


def test_type_transformer() -> None:
    formatter = HtmlFormatter(type_transformers=[(int, lambda value: f"<{value}>")])
    assert formatter.format("{x}", x=1) == "<1>"
    assert formatter.format("{0}", 1) == "<1>"


def test_type_transformer_result_is_inserted_as_is() -> None:
    formatter = HtmlFormatter(type_transformers=[(str, str.upper)])
    assert formatter.format("{0}", "<b>") == "<B>"


def test_type_transformer_matches_exact_type_only() -> None:
    formatter = HtmlFormatter(type_transformers=[(int, lambda value: "int")])
    assert formatter.format("{0}", 1) == "int"
    assert formatter.format("{0}", True) == "True"


def test_type_transformer_does_not_match_subclasses() -> None:
    formatter = HtmlFormatter(type_transformers=[(Shape, lambda value: "shape")])
    assert formatter.format("{0}", Shape()) == "shape"
    assert formatter.format("{0}", Square()) == "&lt;shape&gt;"


def test_format_spec_applies_to_escaped_text() -> None:
    assert HtmlFormatter().format("|{x:>6}|", x="<") == "|  &lt;|"


def test_repr_conversion_applies_to_escaped_text() -> None:
    assert HtmlFormatter().format("{x!r}", x="<") == "'&lt;'"


def test_extend_adds_rules_without_changing_the_original() -> None:
    original = HtmlFormatter(no_escape={"raw"})
    extended = original.extend(
        no_escape={"other"},
        type_transformers=[(int, lambda value: "int")],
    )

    assert extended.format("{raw}{other}", raw="<a>", other="<b>") == "<a><b>"
    assert extended.format("{0}", 1) == "int"

    assert original.format("{other}", other="<b>") == "&lt;b&gt;"
    assert original.format("{0}", 1) == "1"
    assert original.no_escape == frozenset({"raw"})


def test_extend_overrides_type_transformer() -> None:
    original = HtmlFormatter(type_transformers=[(int, lambda value: "old")])
    extended = original.extend(type_transformers=[(int, lambda value: "new")])

    assert extended.format("{0}", 1) == "new"
    assert original.format("{0}", 1) == "old"


def test_extend_accepts_a_single_no_escape_name() -> None:
    formatter = HtmlFormatter().extend(no_escape="raw")
    assert formatter.format("{raw}", raw="<b>") == "<b>"
