import logging
from collections import defaultdict
import re
from utils import open_file
from random import random, seed
from heapq import heappush, heappop, heapify

class CountersCalculation:
    """
    This class calculates the exact and two different approximations of the number of words and their frequency
    in some texts and in different languages.
    We have an exact counter, a fixed probability counter with 1/4, and a space-saving counter.
    """

    def __init__(self, filename, k, threshold=None):
        seed(107658)
        self.filename = filename
        self.k = k
        self.threshold = threshold
        self.fixedProbability = 1 / 4

    def exactCounter(self):  # counter 1
        """
        Calculates the exact number of word occurrences in a text.
        """
        self.wordsOccur1 = defaultdict(int)

        file = open_file(self.filename, option="r")
        while chunk := file.read(1024):
            words = re.findall(r'\b\w+\b', chunk)  # extract words using regex
            for word in words:
                self.wordsOccur1[word.lower()] += 1
        file.close()

        return dict(self.wordsOccur1)

    def fixedProbabilityCounter(self):  # counter 2
        """
        Calculates an approximation of the number of word occurrences in a text,
        using a fixed probability counter by incrementing with probability 1/4.
        """
        self.wordsOccur2 = defaultdict(int)

        file = open_file(self.filename, option="r")
        while chunk := file.read(1024):
            words = re.findall(r'\b\w+\b', chunk)  # extract words using regex
            for word in words:
                if random() < self.fixedProbability:
                    self.wordsOccur2[word.lower()] += 1
        file.close()

        return dict(self.wordsOccur2)

    def estimate_events(self, wordsOccur):
        """
        Estimates the total number of occurrences by multiplying the results of the fixed
        probability counter by the inverse of the probability 1/4.
        """
        self.estimatedOccurFp = {}
        for word, occur in wordsOccur.items():
            self.estimatedOccurFp[word] = int(occur * (1 / self.fixedProbability))  # estimated total count of occurrences

        return dict(self.estimatedOccurFp)

    def spaceSavingCounter(self):  # counter 3
        """
        Calculates the frequency of words in the text using a space-saving counter algorithm,
        tracking the most frequent items in a data stream while using minimal memory.
        """
        k = int(1 / self.threshold)
        self.wordsOccur3 = defaultdict(int)
        min_heap = []
        
        logging.info(f"K SIZE SPACE SAVING: {self.k}")
        file = open_file(self.filename, option="r")
        while chunk := file.read(1024):
            words = re.findall(r'\b\w+\b', chunk)  # extract words using regex
            for word in words:
                word = word.lower()
                keys = self.wordsOccur3.keys()
                if word in keys:
                    self.wordsOccur3[word] += 1
                # elif len(keys) < k:
                elif len(keys) < self.k:
                    self.wordsOccur3[word] = 1
                else:
                    smallestWord, smallestOccur = min(self.wordsOccur3.items(), key=lambda item: item[1])
                    self.wordsOccur3.pop(smallestWord)  # replace item with smallest counter by word
                    self.wordsOccur3[word] = smallestOccur + 1

        file.close()

        logging.info(f"Final word occurrences: {self.wordsOccur3}")

        return dict(self.wordsOccur3)

    def getTopkWords(self, wordsOccur, k=10):
        """
        Returns the top k words, the default value is 10.
        """
        sortedOccur = sorted(wordsOccur.items(), key=lambda item: item[1], reverse=True)  # sort by value: number of occurrences
        topkWords = sortedOccur[:k]

        return dict(topkWords)

    def getLessFrequentWords(self, wordsOccur, k=10):
        """
        Returns the k least frequent words, the default value is 10.
        """
        sortedOccur = sorted(wordsOccur.items(), key=lambda item: item[1])  # sort by value: number of occurrences (ascending)
        leastFrequentWords = sortedOccur[:k]

        return dict(leastFrequentWords)