import unittest

from src.pysparkplug._datatype import DataType
from src.pysparkplug._properties import PropertySet, PropertyValue


class TestProperties(unittest.TestCase):
    def test_basic_property(self):
        properties = PropertySet(
            keys=("int",), values=(PropertyValue(type=DataType.INT32, value=123),)
        )
        pb = properties.to_pb()
        self.assertEqual(len(pb.keys), len(pb.values))
        self.assertEqual(["int"], pb.keys)
        self.assertEqual(123, pb.values[0].int_value)

    def test_nulls(self):
        properties = PropertySet(
            keys=("anything",), values=(PropertyValue(type=DataType.FLOAT, value=None),)
        )
        pb = properties.to_pb()
        self.assertEqual(["anything"], pb.keys)
        self.assertEqual(True, pb.values[0].is_null)
        properties2 = PropertySet.from_pb(pb)
        self.assertEqual(True, properties2.values[0].is_null)
        self.assertEqual(None, properties2.values[0].value)
