"""Generic ``from_dict`` for the response dataclasses.

Every response model is a plain :func:`dataclasses.dataclass`. Rather than hand-
writing a constructor per model, :func:`from_dict` walks a class's fields and
their type hints and builds the object recursively. This keeps the models a
faithful, declarative mirror of the Go response structs.

Design notes:
    * Annotations are real type objects (the model modules deliberately do *not*
      ``from __future__ import annotations``), so ``field.type`` can be read
      directly without resolving forward references.
    * A JSON key that differs from the Python attribute name — e.g. the reserved
      word ``from`` — is declared via ``field(metadata={"json": "from"})``.
    * Unknown JSON keys are ignored and missing keys default to ``None``, so a
      new field added server-side never breaks an older client.
"""

from __future__ import annotations

import dataclasses
import typing
from typing import Any, TypeVar, Union, cast

_NoneType = type(None)

T = TypeVar("T")


def _unwrap_optional(tp: Any) -> tuple[Any, bool]:
    """Return ``(inner, is_optional)`` for ``Optional[T]`` / ``Union[T, None]``."""
    if typing.get_origin(tp) is Union:
        args = [a for a in typing.get_args(tp) if a is not _NoneType]
        if len(args) == 1:
            return args[0], True
        return tp, True
    return tp, False


def _convert_value(tp: Any, value: Any) -> Any:
    if value is None:
        return None

    tp, _ = _unwrap_optional(tp)
    origin = typing.get_origin(tp)

    if origin in (list, typing.List):
        # Guard, not ceremony: a dict reaching a list field used to be iterated
        # as its keys, so a response shaped differently than the model expected
        # produced a list of strings instead of an error. That shipped once.
        if not isinstance(value, (list, tuple)):
            raise TypeError(
                f"expected a list for {tp}, got {type(value).__name__} — the "
                "response shape does not match this model"
            )
        (elem_tp,) = typing.get_args(tp) or (Any,)
        return [_convert_value(elem_tp, v) for v in value]

    if origin in (dict, typing.Dict):
        if not isinstance(value, dict):
            raise TypeError(
                f"expected a mapping for {tp}, got {type(value).__name__} — the "
                "response shape does not match this model"
            )
        args = typing.get_args(tp)
        # Dict[str, SomeModel] builds its values; Dict[str, Any] stays raw.
        if len(args) == 2 and dataclasses.is_dataclass(args[1]):
            return {k: _convert_value(args[1], v) for k, v in value.items()}
        return value

    # ``isinstance(tp, type)`` is not redundant: it rules out the parameterised
    # generics and special forms that also reach here, and it is what lets
    # from_dict be typed as taking a class rather than an instance-or-class.
    if isinstance(tp, type) and dataclasses.is_dataclass(tp) and isinstance(value, dict):
        return from_dict(tp, value)

    return value


def from_dict(cls: type[T], data: dict[str, Any]) -> T:
    """Instantiate dataclass ``cls`` from an API ``data`` object.

    Generic in ``cls`` so that callers get the concrete model type back rather
    than ``Any`` — without it every resource method would silently widen its
    own declared return type.
    """
    if not dataclasses.is_dataclass(cls):
        raise TypeError(f"{cls!r} is not a dataclass")

    kwargs: dict[str, Any] = {}
    for f in dataclasses.fields(cls):
        json_key = f.metadata.get("json", f.name)
        if json_key in data:
            kwargs[f.name] = _convert_value(f.type, data[json_key])
    # The field walk above is what makes this safe; the constructor itself is
    # untypeable from here, so the cast is where the generic contract is paid.
    return cast(T, cast(Any, cls)(**kwargs))
