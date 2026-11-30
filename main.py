# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:45:19 2026

@author: Malak
"""

import os
from preprocessing import tokenize, make_shingles
from similarity import build_shingle_table, jaccard, containment, multi_scale
from sorting import merge_sort
from bst import BST


def read_documents(folder):
    # Read every .txt file in the folder, return list of [name, text]
    documents = []
    for filename in os.listdir(folder):
        if filename.endswith(".txt"):
            path = os.path.join(folder, filename)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            documents.append([filename, text])
    return documents


def label_for(score):
    # Thresholds (we will justify these in the report)
    if score >= 0.60:
        return "High similarity"
    elif score >= 0.30:
        return "Moderate similarity"
    else:
        return "Low similarity"


def main():
    folder = input("Enter the folder path with .txt files: ").strip().strip('"')
    documents = read_documents(folder)

    if len(documents) < 2:
        print("Need at least 2 .txt files in that folder.")
        return

    print("Loaded", len(documents), "documents")

        # Build one hash table per document for each chunk size k = 1, 2, 3
    all_tables = []
    for name, text in documents:
        words = tokenize(text)
        doc_tables = []
        for k in [1, 2, 3]:
            doc_tables.append(build_shingle_table(make_shingles(words, k)))
        all_tables.append(doc_tables)

    # Score every pair with all three measures
    rows = []
    for i in range(len(documents)):
        for j in range(i + 1, len(documents)):
            jac = jaccard(all_tables[i][2], all_tables[j][2])        # k=3
            con = containment(all_tables[i][2], all_tables[j][2])    # k=3
            multi = multi_scale(all_tables[i], all_tables[j])
            rows.append([multi, documents[i][0], documents[j][0], jac, con])

    # Rank with our own merge sort (it sorts by the first item, the multi-scale score)
    ranked = merge_sort(rows)

    # Store in our BST
    tree = BST()
    for row in rows:
        tree.insert(row[0], row[1], row[2])

    print("\nTop 15 pairs (J = Jaccard, C = containment, M = multi-scale)")
    print("-" * 60)
    for multi, a, b, jac, con in ranked[:15]:
        print(a, "vs", b, "| J", round(jac, 2), "| C", round(con, 2),
              "| M", round(multi, 2), "|", label_for(multi))
    print("\nTop 5 pairs read back from the BST:")
    for score, a, b in tree.top_n(5):
        print(a, "vs", b, "->", round(score, 2))    

def analyze(documents):
    # documents = list of [name, text]; returns ranked rows
    all_tables = []
    for name, text in documents:
        words = tokenize(text)
        doc_tables = []
        for k in [1, 2, 3]:
            doc_tables.append(build_shingle_table(make_shingles(words, k)))
        all_tables.append(doc_tables)

    rows = []
    for i in range(len(documents)):
        for j in range(i + 1, len(documents)):
            jac = jaccard(all_tables[i][2], all_tables[j][2])
            con = containment(all_tables[i][2], all_tables[j][2])
            multi = multi_scale(all_tables[i], all_tables[j])
            rows.append([multi, documents[i][0], documents[j][0], jac, con])

    return merge_sort(rows)
def find_shared_words(text_a, text_b):
    # Returns the words of text_a, each marked True if it is part of a 3-word
    # chunk that also appears in text_b
    words_a = tokenize(text_a)
    words_b = tokenize(text_b)

    # Store all 3-word chunks of B in OUR hash table
    table_b = build_shingle_table(make_shingles(words_b, 3))

    marked = []
    for _ in words_a:
        marked.append(False)

    # Slide a window over A; if the chunk is in B, mark its 3 words
    for i in range(len(words_a) - 3 + 1):
        chunk = " ".join(words_a[i:i + 3])
        if table_b.contains(chunk):
            marked[i] = True
            marked[i + 1] = True
            marked[i + 2] = True

    return [words_a, marked]

def explain_pair(text_a, text_b):
    # Builds a short plain-English reason for the score of one pair
    table_a = build_shingle_table(make_shingles(tokenize(text_a), 3))
    table_b = build_shingle_table(make_shingles(tokenize(text_b), 3))

    # Count the 3-word phrases that appear in both documents
    shared = 0
    for key in table_a.keys():
        if table_b.contains(key):
            shared += 1

    smaller = min(table_a.count, table_b.count)
    if smaller == 0:
        return "One of the documents is too short to compare."

    jac = jaccard(table_a, table_b)
    con = containment(table_a, table_b)

    sentence = ("They share " + str(shared) + " of the " + str(smaller) +
                " three-word phrases in the shorter document (" +
                str(round(con * 100)) + "%). ")

    if shared == 0:
        sentence += "No phrases match, so the documents are unrelated."
    elif jac >= 0.8:
        sentence += "Almost the whole text matches, which suggests a direct copy."
    elif con - jac > 0.15:
        sentence += ("Containment is clearly higher than Jaccard, so a large block "
                     "of the shorter text is copied while the rest differs.")
    elif con >= 0.1:
        sentence += ("Some phrases match but many words were changed, which is "
                     "typical of paraphrasing or light editing.")
    else:
        sentence += "Very few phrases match, so the documents are probably unrelated."
    return sentence
if __name__ == "__main__":
    main()