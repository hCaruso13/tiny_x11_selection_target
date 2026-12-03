# tiny_x11_selection_target

Translate between X11 selection target atom names (`UTF8_STRING`,
`COMPOUND_TEXT`, `TEXT`, `STRING`) and their MIME type equivalents.

```python
from tiny_x11_selection_target import target_to_mime, mime_to_target

target_to_mime("UTF8_STRING")
# 'text/plain;charset=utf-8'

mime_to_target("text/plain;charset=iso-2022-jp")
# 'COMPOUND_TEXT'
```

Unknown names raise `UnknownTargetError` or `UnknownMimeError`, both
subclasses of `ValueError`. The two tables are also exported as
`TARGET_TO_MIME` and `MIME_TO_TARGET` for callers that need to enumerate or
build their own dispatch.

## Why this exists

An X11 selection owner advertises formats as atoms (`UTF8_STRING`), while the
applications on the other end of the pipe usually want a MIME type. The
mapping is not a clean bijection: `TEXT` and `STRING` both describe
ISO-8859-1 text and therefore collapse to the same MIME type. Rather than
pretend otherwise, this library picks one canonical MIME type per target and
one preferred target per MIME type. `mime_to_target("text/plain;charset=iso-8859-1")`
returns `TEXT`, the first target declared for that MIME type; the choice is
stable across runs because it follows dictionary insertion order.

## The awkward edge

Lookups are exact and case-sensitive in both directions. X11 atom names are
compared byte-for-byte by the server, so `utf8_string` is not `UTF8_STRING`,
and we do not want to hide a bug in a caller that built an atom name from
user input. Similarly, `mime_to_target("text/plain")` raises
`UnknownMimeError`: we do not guess a charset, because guessing wrong is
worse than telling the caller to be explicit. Normalise your input before
calling if you accept loose forms.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

