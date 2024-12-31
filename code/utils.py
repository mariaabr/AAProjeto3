import sys

def open_file(fname, option="r", encoding='utf-8'):
    """
    Opens a file and deals with exceptions.
    """
    
    try:
        return open(fname, option, encoding=encoding)
    except FileNotFoundError:
        print(f"The file {fname} does not exist")
        sys.exit(1)

def merge_dicts(dict1, dict2):
    """
    Aggregates the estimated values of occurrences in an accumulator dictionary,
    grouping the results of several repetitions.
    """
    
    for letter, occur in dict2.items():
        dict1[letter].append(occur)

def most_frequent(total_top_k_letters, k):
    """
    Calculates the k most frequent letters.
    """

    return {letter: occur for letter, occur in \
        sorted(total_top_k_letters.items(), key=lambda x: sum(x[1]), reverse=True)[:k]}

def less_frequent(total_top_k_letters, k):
    """
    Calculates the k least frequent letters.
    """

    return {letter: occur for letter, occur in \
        sorted(total_top_k_letters.items(), key=lambda x: sum(x[1]))[:k]}

def variance(letterOccur, mean):
    """
    Calculates the variance.
    """

    return sum((x - mean) ** 2 for x in letterOccur) / len(letterOccur)