# Document Similarity & Plagiarism Detector

A Python tool that finds and ranks similar documents. The core data
structures and algorithms are **implemented from scratch**, with no
similarity or plagiarism libraries.

![Results chart](screenshots/chart.png)

## Features
- Reads a folder of `.txt` files and ranks every pair by similarity
- Labels each pair **High / Moderate / Low**
- Web interface with drag-and-drop upload, ranked table, and comparison chart
- Compares three similarity measures side by side

## Built from scratch
| Component | File | Used for |
|---|---|---|
| Hash table (chaining, resizes at load factor 0.75) | `hash_table.py` | Storing shingles |
| Merge sort (divide and conquer) | `sorting.py` | Ranking pairs |
| Binary search tree | `bst.py` | Ordered storage of pairs |

## How it works
1. Clean the text (lowercase, remove punctuation, split into words)
2. Split into overlapping word chunks (shingles), like k-mers in DNA
3. Store the shingles in the custom hash table
4. Score every pair of documents
5. Rank with merge sort and store in the BST

## Similarity measures
- **Jaccard**: shared shingles / all unique shingles
- **Containment** (Broder, 1997): shared shingles / size of the smaller document
- **Multi-scale containment** (my variant building on Broder's containment):
  weighted containment over 1-, 2- and 3-word shingles

## Results on the sample set (20 documents with planted copies)
| Pair type | Jaccard | Multi-scale |
|---|---|---|
| Exact copy | 1.00 | 1.00 |
| Copied half | 0.43 | 0.62 |
| Heavy paraphrase | 0.18 | 0.42-0.44 |
| Unrelated | 0.01 | 0.03-0.04 |

This is a small, AI-generated test set, so it is a demonstration, not a
general benchmark.

## Run it
```bash
pip install flask

# Terminal
python main.py

# Web interface
python app.py        # then open http://127.0.0.1:5000
```
Drag the files from `sample_docs/` onto the page.

## Complexity
- Preprocessing and hashing: O(n·L) for n documents of L words
- Pair comparison: O(n²·L) by analysis
- Sorting: O(P log P) for P pairs
- Measured: runtime grows linearly with document length

## Limitations and future work
- Compares all pairs; an inverted index would scale better
- Word swaps break shingles, so heavy paraphrases score only moderately
- No DNA/protein mode yet (k-mer comparison would be a natural extension)

## About
Course project for CP3 – Algorithms. Individual.
I used Claude to explain concepts, draft the code, and generate the test documents. I ran, tested and reviewed all of the code and can explain and modify it.