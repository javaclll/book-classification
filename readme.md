# Classification of Fiction & Non-Fiction Books

A dependency graph-based NLP classifier that distinguishes between **Fiction** and **Non-fiction** books using syntactic network analysis on book titles and descriptions scraped from [Books to Scrape](https://books.toscrape.com/).

📄 **Full Report:** [Data Science Report (PDF)](./Data%20Science%20Report%20Yugesh.pdf)

---

## Project Overview

While the dataset includes numerical attributes (price, rating, stock availability), book cover images, and text, exploratory analysis showed that numerical and basic visual/character-level features lacked reliable class separation. The project therefore pivots to a **syntactic dependency graph classifier** that extracts class-distinctive vocabularies using eigenvector centrality and local textual context windows.

---

## Dataset

Data were scraped from all 50 catalogue pages of [Books to Scrape](https://books.toscrape.com/) (1,000 books total) using `requests` and `Beautiful Soup`, capturing Book URL, Title, Price, Rating, Stock Availability, Description, Book Cover Image, Cover Image Description, and Category.

- **Fiction (131 books):** Combined the base `Fiction` category (65) with explicit fiction subcategories—`Historical Fiction` (26), `Women's Fiction` (17), `Science Fiction` (16), `Christian Fiction` (6), and `Adult Fiction` (1).
- **Non-fiction (110 books):** Retained strictly books labeled `Non-fiction`, excluding ambiguous categories (e.g., Biography, Travel) due to the lack of an explicit naming rule.
- **Train / Test Split:** 80:20 stratified split to preserve class balance while keeping the test set completely isolated until final evaluation.

| Split                  | Fiction | Non-fiction |  Total  |
| :--------------------- | :-----: | :---------: | :-----: |
| **Training Set (80%)** |   104   |     88      | **192** |
| **Test Set (20%)**     |   27    |     22      | **49**  |
| **Total**              | **131** |   **110**   | **241** |

---

## Exploratory Data Analysis & Feature Selection

All exploratory analysis was conducted strictly on the training set to prevent data leakage.

| Feature Group                        | Analysis Performed                                                                 | Finding & Decision                                                                                                |
| :----------------------------------- | :--------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- |
| **Price & Rating**                   | Website metadata inspection                                                        | Randomly assigned by the site — **excluded**.                                                                     |
| **Stock Availability**               | Density histograms, KDE, base-2 Jensen-Shannon Divergence                          | Weak visual separation with JSD = `0.0899` — **excluded**.                                                        |
| **Book Cover Images**                | Normalized RGB & grayscale pixel intensity histograms across 10 stratified subsets | Aggregated brightness differences (more near-white pixels in Non-fiction) reversed across subsets — **excluded**. |
| **Cover Image Description**          | Character-level comparison against Title                                           | Exact duplicate of `Title` across all training books — **dropped**.                                               |
| **Character Frequencies**            | Relative character distributions across 10 stratified subsets                      | Patterns (`e`/`h` vs. `n`/`o`) were unstable and reversed across subsets — **excluded**.                          |
| **Title + Description (Word-Level)** | Syntactic dependency networks + eigenvector centrality                             | Revealed clear, interpretable vocabulary separation — **selected**.                                               |

---

## Methodology: Dependency Graph-Based Classifier

1. **Syntactic Parsing (`spaCy`):** Combine each book's `Title + Description` and run tokenization, dependency parsing, and lemmatization so grammatical variants collapse into a single lemma node.
2. **Class Network Construction (`NetworkX`):** Build two weighted undirected/dependency graphs on the training data—one for Fiction, one for Non-fiction—where nodes are lemmas and edge weights reflect syntactic dependency frequencies.
3. **Centrality & Vocabulary Extraction:** Compute **eigenvector centrality** separately for each network, isolate lemmas unique to a single class, and rank them by centrality score.
   - _Sample Fiction lemmas:_ `bride`, `granddaughter`, `servant`, `betrayal`, `wedding`, `runaway`, `thriller`, `frugal`, `destiny`
   - _Sample Non-fiction lemmas:_ `method`, `practice`, `information`, `researcher`, `guidebook`, `economy`, `recipe`, `training`
4. **Vocabulary Extension:** Evaluated two expansion strategies via 5-fold stratified cross-validation:
   - _Graph neighbor expansion_ degraded performance by pulling in less discriminative lemmas.
   - _Local textual context window (`Y`)_—adding lemmas within a window around each top-`N` lemma in training texts—consistently improved validation metrics.
5. **Inference:** Lemmatize an unseen book's `Title + Description`, count matches against each class vocabulary, normalize by vocabulary size, and assign the class with the higher normalized score.

---

## Results

Hyperparameters were tuned via **5-fold stratified cross-validation** on the training set across `N ∈ [50, 300]` top lemmas and context window sizes `Y ∈ [0, 4]`. The optimal configuration (**`N = 250, Y = 4`**) was then refit on the full 192-book training set and evaluated on the held-out 49-book test set (with **Fiction** as the positive class).

| Evaluation                                      |   Accuracy   |  Precision   |    Recall    |
| :---------------------------------------------- | :----------: | :----------: | :----------: |
| **5-Fold Cross-Validation Mean** (`N=250, Y=4`) |   `0.7915`   |   `0.7854`   |   `0.8457`   |
| **Held-Out Test Set** (49 books)                | **`0.8367`** | **`0.8800`** | **`0.8148`** |

### Test Set Confusion Matrix (41 / 49 Correct)

|                        | Predicted Fiction | Predicted Non-fiction |
| :--------------------- | :---------------: | :-------------------: |
| **Actual Fiction**     |      22 (TP)      |        5 (FN)         |
| **Actual Non-fiction** |      3 (FP)       |        19 (TN)        |

---

## Limitations & Future Work

- **Lexical Overlap Dependency:** Because classification relies on matching lemmatized tokens against training-derived vocabularies, performance may degrade on books with substantially different vocabularies.
- **Small Evaluation Set:** With 49 test books, each single prediction shifts accuracy by `2.04%`.
- **Next Steps:** Incorporate semantic representations (e.g., sentence embeddings) to capture meaning beyond exact lexical matches, and explore richer visual feature extractors for book covers.

---

## Tech Stack

- **Data Collection:** `requests`, `Beautiful Soup`
- **NLP & Graph Analysis:** `spaCy`, `NetworkX`
- **Data Processing & Evaluation:** `pandas`, `NumPy`, `scikit-learn`
- **Visualization:** `Matplotlib`, `Seaborn`

---

## Author

**Yugesh Upadhyaya Luitel**  
EDISS, Åbo Akademi University
