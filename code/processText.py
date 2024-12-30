import logging
import re
from utils import open_file
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords')

class textProcessor:
    def __init__(self, filename, language):
        self.filename = filename
        self.text = open_file(self.filename)
        self.language = language

    def extractGutenbergText(self):
        """
        Extracts the main text content of a Project Gutenberg eBook, 
        removing the header and footer.
        """
        
        startMarker = "*** START OF THE PROJECT GUTENBERG EBOOK"
        endMarker = "*** END OF THE PROJECT GUTENBERG EBOOK"

        with open(self.filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()

        book = False
        extractedText = []

        for line in lines:
            if startMarker in line:
                book = True
                continue  # ignores until start marker

            elif endMarker in line:
                book = False
                break  # stops reading after finding the end marker

            if book:
                extractedText.append(line)

        self.text = '\n'.join(extractedText)

    def removePunctuation(self):
        """
        Removes the text punctuation.
        """
        
        cleanedText = re.sub(r'[^\w\s]', '', self.text)
        self.text = cleanedText
    
    def removeStopwords(self):
        """
        Removes the text stopwords by language of the text.
        """
        
        stopwordsText = set(stopwords.words(self.language))
        words = self.text.split()
        filteredWords = [word for word in words if word.lower() not in stopwordsText]

        filteredText = ' '.join(filteredWords)
        self.text = filteredText

    def convertToLowercase(self):
        """
        Converts text to lowercase.
        """
        
        lowerText = self.text.lower()
        self.text = lowerText

    def saveProcessedText(self):
        """
        Saves the new extracted text in the original file.
        """
        
        with open(self.filename, 'w', encoding='utf-8') as f:
            f.write(self.text)

    def processText(self):
        """
        Processes the original text by applying all the following functions.
        """
        
        self.extractGutenbergText()
        logging.info("Gutenberg text extracted.")
        
        self.removePunctuation()
        logging.info("Punctuation removed.")
        
        self.removeStopwords()
        logging.info("Stopwords removed.")
        
        self.convertToLowercase()
        logging.info("Text converted to lower text.")
        
        self.saveProcessedText()
        logging.info(f"Processed text stored in '{self.filename}'.")