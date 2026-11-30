# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:35:16 2026

@author: Malak
"""

class Node:
    def __init__(self, score, doc_a, doc_b):
        self.score = score
        self.doc_a = doc_a
        self.doc_b = doc_b
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, score, doc_a, doc_b):
        new_node = Node(score, doc_a, doc_b)
        self.size += 1
        if self.root is None:
            self.root = new_node
            return
        current = self.root
        while True:
            if score < current.score:
                if current.left is None:
                    current.left = new_node
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = new_node
                    return
                current = current.right

    def in_order_descending(self):
        # Right, node, left gives biggest score first
        result = []
        self._walk(self.root, result)
        return result

    def _walk(self, node, result):
        if node is None:
            return
        self._walk(node.right, result)
        result.append([node.score, node.doc_a, node.doc_b])
        self._walk(node.left, result)

    def top_n(self, n):
        return self.in_order_descending()[:n]


if __name__ == "__main__":
    tree = BST()
    tree.insert(0.20, "A", "B")
    tree.insert(0.87, "C", "D")
    tree.insert(0.55, "E", "F")
    tree.insert(0.63, "G", "H")
    for item in tree.in_order_descending():
        print(item)