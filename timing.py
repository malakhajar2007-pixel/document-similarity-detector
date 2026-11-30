# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 21:20:50 2026

@author: Malak
"""

import time
from main import analyze, read_documents


def make_docs(base, n):
    # Build n documents by reusing the real ones (renamed so names differ)
    docs = []
    for i in range(n):
        name, text = base[i % len(base)]
        docs.append(["copy" + str(i) + "_" + name, text])
    return docs


def lengthen(base, factor):
    # Make each document longer by joining it with other documents' text
    docs = []
    for i in range(len(base)):
        text = ""
        for f in range(factor):
            text += base[(i + f) % len(base)][1] + " "
        docs.append([base[i][0], text])
    return docs


def timed(docs):
    start = time.perf_counter()
    analyze(docs)
    return time.perf_counter() - start


def main():
    folder = input("Enter the folder path (test_docs_big): ").strip().strip('"')
    base = read_documents(folder)

    print("\nTest 1: effect of NUMBER of documents")
    print("docs | pairs | seconds")
    for n in [5, 10, 20, 40, 80]:
        seconds = timed(make_docs(base, n))
        print(n, "|", n * (n - 1) // 2, "|", round(seconds, 3))

    print("\nTest 2: effect of DOCUMENT LENGTH (20 documents)")
    print("length factor | avg words | seconds")
    for factor in [1, 2, 4, 8]:
        docs = lengthen(base[:20], factor)
        words = sum(len(text.split()) for name, text in docs) // len(docs)
        print(factor, "|", words, "|", round(timed(docs), 3))


if __name__ == "__main__":
    main()