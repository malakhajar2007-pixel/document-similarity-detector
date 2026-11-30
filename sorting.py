# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:02:05 2026

@author: Malak
"""

def merge_sort(items):
    # Base case: 0 or 1 item is already sorted
    if len(items) <= 1:
        return items

    # DIVIDE: split the list into two halves
    middle = len(items) // 2
    left_half = merge_sort(items[:middle])
    right_half = merge_sort(items[middle:])

    # COMBINE: merge the two sorted halves
    return merge(left_half, right_half)


def merge(left, right):
    result = []
    i = 0   # position in left
    j = 0   # position in right

    # Take the larger front item each time (descending order)
    while i < len(left) and j < len(right):
        if left[i][0] >= right[j][0]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # One side is empty; copy whatever remains on the other
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1

    return result


if __name__ == "__main__":
    pairs = [
        [0.20, "A", "B"],
        [0.87, "C", "D"],
        [0.55, "E", "F"],
        [0.63, "G", "H"],
    ]
    for p in merge_sort(pairs):
        print(p)
