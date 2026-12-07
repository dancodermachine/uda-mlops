"""
Restore NumPy names removed in NumPy 2.0 that deepchecks 0.19.1 (and imgaug)
still use, such as np.Inf and np.NaN.

NumPy 1.x has no builds for Python 3.14, so NumPy is patched instead.
Import this module before any deepchecks import.
"""

import numpy as np

_REMOVED = {"Inf": np.inf, "NaN": np.nan, "NINF": -np.inf, "complex": complex}
for _name, _value in _REMOVED.items():
    if not hasattr(np, _name):
        setattr(np, _name, _value)

if not hasattr(np, "sctypes"):
    np.sctypes = {
        "int": [np.int8, np.int16, np.int32, np.int64],
        "uint": [np.uint8, np.uint16, np.uint32, np.uint64],
        "float": [np.float16, np.float32, np.float64],
        "complex": [np.complex64, np.complex128],
        "others": [bool, object, bytes, str, np.void],
    }
