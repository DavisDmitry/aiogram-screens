"""HTML-safe string formatting for message text.

``HtmlFormatter`` follows ``str.format`` and escapes substituted values for
Telegram's HTML parse mode by default, so untrusted data can't inject tags.
"""

import html
import string
from collections.abc import Callable, Iterable, Mapping, Sequence
from types import MappingProxyType
from typing import Any, Final, Self, TypeAlias, final

# Renders a single value. The result is inserted into the template as is, so
# it must already be safe for the target markup.
Transformer: TypeAlias = Callable[[Any], str]


@final
class HtmlFormatter(string.Formatter):
    """A ``str.format``-compatible formatter that escapes values as HTML.

    Attribute and index access (``{user.name}``, ``{items[0]}``) is resolved
    on the original object; only the resulting value is escaped.

    Field names listed in ``no_escape`` are inserted as ``str(value)`` with
    neither escaping nor type transformation. The check uses the top-level
    field name, so ``no_escape={"user"}`` also applies to ``{user.name}``.
    Positional fields (``{0}``) have integer keys and can't opt out.

    ``type_transformers`` maps an exact type to a renderer. Lookup uses
    ``type(value)``, not ``isinstance``, so a transformer registered for
    ``int`` does not apply to ``bool`` or to subclasses. A transformer
    replaces :meth:`escape` entirely, so it is responsible for returning safe
    HTML: registering one for ``str`` disables escaping for every string.

    Example:
        >>> HtmlFormatter().format("<b>{name}</b>", name="<script>")
        '<b>&lt;script&gt;</b>'
    """

    def __init__(
        self,
        no_escape: Iterable[str] = (),
        type_transformers: Sequence[tuple[type[Any], Transformer]] = (),
    ) -> None:
        super().__init__()
        self.no_escape: Final[frozenset[str]] = self._normalize_no_escape(no_escape)
        self.type_transformers: Final[Mapping[type[Any], Transformer]] = (
            MappingProxyType(dict(type_transformers))
        )

    @staticmethod
    def _normalize_no_escape(value: Iterable[str]) -> frozenset[str]:
        """Accept a single field name as well as an iterable of names."""
        if isinstance(value, str):
            value = (value,)
        return frozenset(value)

    def extend(
        self,
        no_escape: Iterable[str] = (),
        type_transformers: Sequence[tuple[type[Any], Transformer]] = (),
    ) -> Self:
        """Return a new formatter with extra rules.

        ``no_escape`` names are added to the existing set. Type transformers
        are merged, and an entry for an already registered type replaces the
        old one. The original formatter is left unchanged.
        """
        return HtmlFormatter(
            no_escape=self.no_escape | self._normalize_no_escape(no_escape),
            type_transformers=(*self.type_transformers.items(), *type_transformers),
        )

    @staticmethod
    def escape(value: Any) -> str:
        """Render ``value`` as text that is safe inside an HTML element.

        Only ``&``, ``<`` and ``>`` are replaced. Quotes matter in attribute
        values, not in message text, and escaping them would produce entities
        that Telegram doesn't document for HTML messages.
        """
        return html.escape(str(value), quote=False)

    def get_field(
        self, field_name: str, args: Sequence[Any], kwargs: Mapping[str, Any]
    ) -> tuple[Any, str | int]:
        """Resolve a field and render its value for HTML.

        The base implementation resolves attribute and index access on the
        original objects; this override then applies ``no_escape``, a matching
        type transformer, or :meth:`escape`. The result is a plain string, so
        conversions (``!r``) and format specs (``:>10``) apply to the escaped
        text rather than to the original object.
        """
        value, used_key = super().get_field(field_name, args, kwargs)
        if used_key in self.no_escape:
            return str(value), used_key
        return self.type_transformers.get(type(value), self.escape)(value), used_key
