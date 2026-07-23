import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    corpus_dict = {}
    for item in corpus:
        corpus_dict[item] = ( 1 - damping_factor)/len(corpus)
    
    for item in corpus[page]:
        corpus_dict[item] += damping_factor/len(corpus[page])
    
    return corpus_dict


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    corpus_dict = {}
    for item in corpus:
        corpus_dict[item] = 0
    current_site = random.choice(list(corpus.keys()))
    corpus_dict[current_site] += 1
    index = 1
    while True:
        if index == n:
            break
        chances = transition_model(corpus, current_site, damping_factor)
        random_index = random.choices(range(len(list(chances.values()))), weights = list(chances.values()))
        current_site = list(chances.keys())[random_index[0]]
        corpus_dict[current_site] += 1
        index += 1
    
    for item in corpus_dict:
        corpus_dict[item] = corpus_dict[item]/n
    
    return corpus_dict




def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    corpus_dict = {}
    for item in corpus:
        corpus_dict[item] = 1/len(corpus)
    first = True
    while True:
        if first == True:
            first = False
        else:
            finished = True
            for item in corpus_dict:
                if round(corpus_dict[item],4) != round(previous_dict[item],4):
                    finished = False
                    break
            if finished == True:
                return corpus_dict
                
        previous_dict = corpus_dict.copy()
        corpus_dict = {}
        for item in corpus:
            corpus_dict[item] = (1- damping_factor)/len(corpus)
        for item in previous_dict:
            if len(corpus[item]) > 0:
                give_away = damping_factor *(previous_dict[item] / len(corpus[item]))
                for site in corpus[item]:
                    corpus_dict[site] += give_away
            else:
                for site in corpus_dict:
                    corpus_dict[site] += damping_factor*(previous_dict[item]/len(previous_dict))


if __name__ == "__main__":
    main()
