# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:15:03 2026

@author: Malak
"""

def clean_text(text):
    # Step 1: lowercase
    text = text.lower()

    # Step 2: remove punctuation (keep only letters, digits, spaces)
    cleaned = ""
    for ch in text:
        if ch.isalnum() or ch == " ":
            cleaned += ch
        else:
            cleaned += " "   # replace punctuation with a space

    return cleaned


def tokenize(text):
    # Step 3: split into words (split() also removes extra spaces)
    return clean_text(text).split()


def make_shingles(words, k=3):
    # Slide a window of k words across the list
    shingles = []
    for i in range(len(words) - k + 1):
        chunk = " ".join(words[i:i + k])
        shingles.append(chunk)
    return shingles


# Self-test: runs only when this file is executed directly
if __name__ == "__main__":
    sample = "The Data Structures, and Algorithms!"
    words = tokenize(sample)
    print(words)
    print(make_shingles(words, 3))