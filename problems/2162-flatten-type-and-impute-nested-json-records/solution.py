import math
import re
import statistics

# Decide rules for null/digit signs
NULL_STRINGS = {"", "null", "none", "nan", "n/a"}
INT_RE = re.compile(r'[+-]?\d+')

# Normalize keys
def _norm_key(key):
    return str(key).strip().lower().replace(" ", "_").replace("-", "_")

# Apply the value_typing for every base case (leaf)
def _convert(value):
    # check for string value
    if isinstance(value, str):
        # strip & lowercase
        s = value.strip()
        low = s.lower()
        # return None for all keys in None mapping
        if low in NULL_STRINGS:
            return None
        # return boolean value for strings in T/F
        if low == "true":
            return True
        if low == "false":
            return False
        # return digits (int/float)
        if INT_RE.fullmatch(s):
            return int(s)
        if any(c.isdigit() for c in s):
            try:
                return float(s)
            except ValueError:
                pass
        return s
    
    # edge case: not string and connot convert to digits
    if isinstance(value, float) and math.isnan(value):
        return None
    
    return value

# Recursively flatten each object into out
def _flatten(obj, path, sep, out):
    if isinstance(obj, dict):
        # obj is dict: normalize key and add the sep to the leaf, then recursively flatten
        if not obj:
            # empty dict {} or empty list [] --> record it as single column with value None
            if path is not None:
                out[path] = None
            return
        for k, v in obj.items():
            seg = _norm_key(k)
            _flatten(v, seg if path is None else path + sep + seg, sep, out)
    elif isinstance(obj, list):
        # obj is list: assign the index + normalize key, then recursively flatten 
        if not obj:
            if path is not None:
                out[path] = None
            return
        for idx, v in enumerate(obj):
            seg = str(idx)
            _flatten(v, seg if path is None else path + sep + seg, sep, out)
    else:
        # convert the base case
        out[path] = _convert(obj)
            
# Flatten nested dict records into aligned, typed, median-imputed flat rows
def flatten_records(records: list, sep: str = ".") -> list:
    """Flatten nested dict records into aligned, typed, median-imputed flat rows."""
    # step 1: flatten each record and type its values
    flat_rows = []
    for rec in records:
        row = {}
        _flatten(rec, None, sep, row)
        flat_rows.append(row)

    # step 2: align columns: union of all keys, sorted, None where missing
    # list EVERY columns: every row gets every column, in the same sorted order
    columns = sorted({col for row in flat_rows for col in row})
    # rebuild every row against the master column list (same order)
    table = [{col: row.get(col) for col in columns} for row in flat_rows]
    
    # step 3: impute using medians for numeric columns
    for col in columns:
        present = [row[col] for row in table if row[col] is not None]
        if not present:
            continue
        # check ALL non-null columns for numeric (exclude boolean)
        is_numeric = all(
            isinstance(v, (float, int)) and not isinstance(v, bool)
        for v in present
        )
        if not is_numeric:
            continue
        fill = float(statistics.median(present))
        for row in table:
            if row[col] is None:
                row[col] = fill


    return table
