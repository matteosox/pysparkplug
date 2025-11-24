"""Module defining the PropertySet and PropertyValue dataclasses"""

import dataclasses
from typing import Optional, Union

from pysparkplug._datatype import DataType
from pysparkplug._protobuf import (
    PropertySet as PB_PropertySet,
)
from pysparkplug._protobuf import (
    PropertyValue as PB_PropertyValue,
)
from pysparkplug._types import Self

__all__ = ["PropertySet", "PropertyValue"]


@dataclasses.dataclass(frozen=True)
class PropertyValue:
    """Class representing a Sparkplug B property value

    Args:
        type:
            datatype associated with this property value
        value:
            the value of the property
        is_null:
            if this is null - explicitly say so rather than using -1, false, etc
    """

    type: DataType
    value: Optional[
        Union[int, float, bool, str, "PropertySet", tuple["PropertySet", ...]]
    ] = None
    is_null: Optional[bool] = None

    def to_pb(self, include_dtype: bool) -> PB_PropertyValue:  # type: ignore[reportInvalidTypeForm]
        property_value = PB_PropertyValue()
        if include_dtype:
            property_value.type = self.type
        if self.is_null or self.value is None:
            property_value.is_null = True
        elif isinstance(self.value, PropertySet):
            setattr(property_value, "propertyset_value", self.value.to_pb())
        elif isinstance(self.value, tuple):
            setattr(
                property_value,
                "propertysets_value",
                (value.to_pb() for value in self.value),
            )
        else:
            setattr(property_value, self.type.field, self.value)
        return property_value

    @classmethod
    def from_pb(cls, property_value: PB_PropertyValue) -> Self:  # type: ignore[reportInvalidTypeForm]
        valueType = (
            property_value.type if property_value.HasField("type") else DataType.UNKNOWN
        )
        is_null = property_value.is_null if property_value.HasField("is_null") else None
        if is_null:
            value = None
        else:
            value_field = property_value.WhichOneof("value")
            if value_field == "PropertSet":
                value = PropertySet.from_pb(getattr(property_value, value_field))
            elif value_field == "PropertySetList":
                value = tuple(PropertySet.from_pb(val) for val in property_value.value)
            else:
                value = getattr(property_value, value_field)

        return cls(type=valueType, is_null=is_null, value=value)


@dataclasses.dataclass(frozen=True)
class PropertySet:
    """Class representing an array of Sparkplug B properties

    Args:
        keys:
            names of the properties
        values:
            values of the properties
    """

    keys: tuple[str, ...]
    values: tuple[PropertyValue, ...]

    def to_pb(self) -> PB_PropertySet:  # type: ignore[reportInvalidTypeForm]
        property_set = PB_PropertySet()
        property_set.keys.extend(self.keys)
        property_set.values.extend(
            value.to_pb(value.type is not None) for value in self.values
        )
        return property_set

    @classmethod
    def from_pb(cls, property_set: PB_PropertySet) -> Self:  # type: ignore[reportInvalidTypeForm]
        return cls(
            keys=tuple(property_set.keys),
            values=tuple(PropertyValue.from_pb(val) for val in property_set.values),
        )
