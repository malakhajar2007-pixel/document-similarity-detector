# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:22:12 2026

@author: Malak
"""

from hash_table import HashTable


def build_shingle_table(shingles):
    # Store each unique shingle as a key in OUR hash table
    table = HashTable()
    for s in shingles:
        table.put(s, True)
    return table


def jaccard(table_a, table_b):
    # Shared shingles = keys of A that are also in B
    shared = 0
    for key in table_a.keys():
        if table_b.contains(key):
            shared += 1

    # Union = A + B - shared (so shared ones aren't counted twice)
    union = table_a.count + table_b.count - shared

    if union == 0:
        return 0.0
    return shared / union

def containment(table_a, table_b):
    # What fraction of the SMALLER document appears in the other one?
    shared = 0
    for key in table_a.keys():
        if table_b.contains(key):
            shared += 1

    smaller = min(table_a.count, table_b.count)
    if smaller == 0:
        return 0.0
    return shared / smaller


def multi_scale(tables_a, tables_b):
    weights = [1, 2, 3]   # longer chunks count more
    total = 0.0
    used = 0
    for idx in range(len(weights)):
        # skip a chunk size if neither document has any chunks of that size
        if tables_a[idx].count == 0 and tables_b[idx].count == 0:
            continue
        total += weights[idx] * containment(tables_a[idx], tables_b[idx])
        used += weights[idx]
    if used == 0:
        return 0.0
    return total / used


if __name__ == "__main__":
    a = build_shingle_table(["the data structures", "data structures and", "structures and algorithms"])
    b = build_shingle_table(["the data structures", "data structures and", "something else here"])
    print(jaccard(a, b))   # shared 2, union 4 -> 0.5