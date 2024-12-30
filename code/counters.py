import logging
from collections import defaultdict
import re
from utils import open_file
from random import random, seed

class CountersCalculation:
    """
	This class calculates the exact and two different approximations of the number of letters and frequency
    in some texts and in different languages.
    We have an exact counter, a fixed probability counter with 1/4 and a space saving counter.
	"""

    def __init__(self, filename, k, theresold=None):
        seed(107658)
        self.filename = filename
        self.k = k
        self.theresold = theresold
        self.fixedProbability = 1/4

    def exactCounter(self): # counter 1
        """
        Calculates the exact number of letters occurences in a text.
        """
        
        self.lettersOccur1 = defaultdict(int) # leads with inexisting keys

        file = open_file(self.filename, option="r")
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    self.lettersOccur1[letter.upper()] += 1
        file.close

        return dict(self.lettersOccur1)

    def fixedProbabilityCounter(self): # counter 2
        """
        Calculates an approximation of the number of letters occurences in a text,
        using a fixed probability counter by incrementing with probability 1/4, on average, incrementing for 1/4 of the events.
        """
        
        self.lettersOccur2 = defaultdict(int) # leads with inexisting keys
        
        file = open_file(self.filename, option="r")
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    if random() < self.fixedProbability: # on average, incrementing for 1/4 of the events
                        self.lettersOccur2[letter.upper()] += 1
        file.close

        return dict(self.lettersOccur2)
    
    def estimate_events(self, lettersOccur):
        """Estimates the total number of occurences by multiplying the results of the fixed
        probability counter by the inverse of the probability 1/4.
        """
        
        self.estimatedOccurFp = {}
        for letter, occur in lettersOccur.items():
            self.estimatedOccurFp[letter] = int(occur * (1 / self.fixedProbability)) # estimated total count of occurencies

        return dict(self.estimatedOccurFp)

    def spaceSavingCounter(self): # counter 3
        """
        Calculates the frequency of the letters of the text by using a space saving counter algorithm,
        tracking the most frequent items in a data stream while using minimal memory.
        """

        self.k = min(int(1 / self.theresold), 40)  # limit k to 40 letters (counts with different letters such as german and other ones) with a 7% margin of error
        self.lettersOccur3 = defaultdict(int) # leads with inexisting keys
        
        file = open_file(self.filename, option="r")
        
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    keys = self.lettersOccur3.keys()
                    if letter.upper() in keys:
                        self.lettersOccur3[letter.upper()] += 1
                    elif len(keys) < self.k:
                        self.lettersOccur3[letter.upper()] = 1
                    else:
                        smallestLetter, smallestOccur = min(self.lettersOccur3.items(), key=lambda item: item[1])
                        self.lettersOccur3.pop(smallestLetter) # replace item with smallest counter by letter
                        self.lettersOccur3[letter.upper()] = smallestOccur + 1
        file.close

        return dict(self.lettersOccur3)
    
    def getTopkLetters(self, lettersOccur, k=10):
        """
        Returns the top k letters,
        the default value is 10.
        """
        
        sortedOccur = sorted(lettersOccur.items(), key=lambda item: item[1], reverse=True) # sort by value: number of occurencies
        topkLetters = sortedOccur[:k]

        return dict(topkLetters)