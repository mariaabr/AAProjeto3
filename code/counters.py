import logging
from collections import defaultdict
import re
from utils import open_file
from random import random, seed

# TODO: add description in each function

class CountersCalculation:
    """
	This class calculates the exact and two different approximations of the number of letters and frequency
    in some texts and in different languages.
    We have an exact counter, a fixed probability counter with 1/4 and a space-saving counter.
	"""

    def __init__(self, filename, k, theresold=None):
        seed(107658)
        self.filename = filename
        self.k = k
        self.theresold = theresold
        self.fixedProbability = 1/4

    def exactCounter(self): # counter 1
        self.lettersOccur1 = defaultdict(int) # leads with inexisting keys
        
        file = open_file(self.filename, option="r")
        
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    self.lettersOccur1[letter.upper()] += 1

        file.close

        return self.lettersOccur1

    def fixedProbabilityCounter(self): # counter 2
        self.lettersOccur2 = defaultdict(int) # leads with inexisting keys
        
        file = open_file(self.filename, option="r")
        
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    # TODO: verify fixed probability
                    if random() < self.fixedProbability: # on average, incrementing for 1/4 of the events
                        self.lettersOccur2[letter.upper()] += 1

        file.close

        return self.lettersOccur2
    
    def estimate_events(self):
        # estimated total count of occurencies
        self.estimatedOccurFp = {}
        for letter, occur in self.estimatedOccurFp.items():
            self.estimatedOccurFp[letter] = int(occur * (1 / self.fixedProbability)) 

    def savingSpaceCounter(self): # counter 3
        # k = 1/self.theresold
        self.lettersOccur3 = defaultdict(int) # leads with inexisting keys
        
        file = open_file(self.filename, option="r")
        
        while chunk := file.read(1024):
            for letter in chunk:
                if letter.isalpha(): # verify if each letter is actually alpha numeric
                    # TODO: verify k first elements
                    keys = self.lettersOccur3.keys()
                    if letter.upper() in keys:
                        self.lettersOccur3[letter.upper()] += 1
                    elif len(keys) < self.k:
                        self.lettersOccur3[letter.upper()] = 1
                    else:
                        # sortedOccur3 = sorted(self.lettersOccur3.items(), key=lambda item: item[1]) # sort by value: number of occurencies
                        smallestLetter, smallestOccur = min(self.lettersOccur3.items(), key=lambda item: item[1])
                                                
                        self.lettersOccur3.pop(smallestLetter) # replace item with smallest counter by letter
                        self.lettersOccur3[letter.upper()] = smallestOccur + 1
        file.close

        return self.lettersOccur3