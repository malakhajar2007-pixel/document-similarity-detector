# -*- coding: utf-8 -*-
"""
Created on Wed Nov 18 14:51:03 2026

@author: Malak
"""
class HashTable:
    def __init__(self, size=16):
        self.size = size
        self.count = 0
        self.buckets = [[] for _ in range(size)]  # each shelf is a list

    def _hash(self, key):
        # Our own hash function: turn a string into a number
        total = 0
        for ch in key:
            total = (total * 31 + ord(ch)) % 1000000007
        return total % self.size

    def put(self, key, value):
        shelf = self.buckets[self._hash(key)]
        for pair in shelf:
            if pair[0] == key:      # key already exists: update it
                pair[1] = value
                return
        shelf.append([key, value])  # new key: add to the shelf
        self.count += 1
        if self.count / self.size > 0.75:   # too crowded
            self._resize()

    def get(self, key, default=None):
        shelf = self.buckets[self._hash(key)]
        for k, v in shelf:
            if k == key:
                return v
        return default

    def contains(self, key):
        shelf = self.buckets[self._hash(key)]
        for k, v in shelf:
            if k == key:
                return True
        return False

    def _resize(self):
        old = self.buckets
        self.size *= 2
        self.buckets = [[] for _ in range(self.size)]
        self.count = 0
        for shelf in old:
            for k, v in shelf:
                self.put(k, v)

    def keys(self):
        result = []
        for shelf in self.buckets:
            for k, v in shelf:
                result.append(k)
        return result

if __name__ == "__main__":
   h = HashTable()
   h.put("data structures", 1)
   h.put("structures and", 2)
   print(h.get("data structures"))  
   print(h.contains("hello"))        

   big = HashTable()
   for i in range(100):
       big.put("word" + str(i), i)
   print(big.size)         
   print(big.get("word42"))  
   print(len(big.keys()))         
 