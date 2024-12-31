from math import sqrt
import os
from statistics import mean
from collections import defaultdict
import logging
import time
from countersWords import CountersCalculation
import matplotlib.pyplot as plt
from utils import merge_dicts, most_frequent, less_frequent, variance
from tabulate import tabulate
from processText import textProcessor

class Main:
    def __init__(self, filename,  k=200, repetitions=1000, threshold=7e-2):  # 7% de erro
        self.filename = filename
        self.repetitions = repetitions
        self.k = k
        self.threshold = threshold

        self.resultsDir = "results"
        self.plotsDir = os.path.join(self.resultsDir, "plots")
        os.makedirs(self.resultsDir, exist_ok=True)
        os.makedirs(self.plotsDir, exist_ok=True)

        # create an instance of the counters calculation class
        self.counters = CountersCalculation(self.filename, self.k, self.threshold)

    def testCounters(self):
        """
        Tests the three different counters and retrieves the occurences of each word,
        the top k words and the statistics like averages values, mae and mre.
        """

        # exact counter
        logging.info("Testing Exact Counter...")
        exactCounts = self.counters.exactCounter()
        logging.info(f"Exact Counter Results: {exactCounts}")
        exactCountTopK = self.counters.getTopkWords(exactCounts, self.k)
        exactCountBottomK = self.counters.getLessFrequentWords(exactCounts, self.k)

        # fixed probability counter with 1/4
        logging.info("Testing Fixed Probability Counter 1/4...")
        fixedProbCounts = self.counters.fixedProbabilityCounter()
        logging.info(f"Fixed Probability Counter 1/4 Results: {fixedProbCounts}")
        
        # estimate the events (for fixed probability counter)
        estimatedOccurFp = self.counters.estimate_events(fixedProbCounts)
        logging.info(f"Estimated Events for Fixed Probability Counter: {estimatedOccurFp}")
        estimatedFixedProbCountTopK = self.counters.getTopkWords(estimatedOccurFp, self.k)
        estimatedFixedProbCountBottomK = self.counters.getLessFrequentWords(estimatedOccurFp, self.k)

        # space saving counter
        logging.info("Testing Space Saving Counter...")
        spaceSavingCounts = self.counters.spaceSavingCounter()
        logging.info(f"Space Saving Counter Results: {spaceSavingCounts}")
        spaceSavingCountTopK = self.counters.getTopkWords(spaceSavingCounts, self.k)
        # spaceSavingCountBottomK = self.counters.getLessFrequentWords(spaceSavingCounts, self.k) # does not work for the less frequent works since it is always saving space

        # top k words for each counter
        logging.info(f"\nTop {self.k}  words for each counter")
        logging.info(f"Exact Counter Top {self.k} Results: {exactCountTopK}")
        logging.info(f"Estimated Events for Fixed Probability Counter Top {self.k} Results: {estimatedFixedProbCountTopK}")
        logging.info(f"Space Saving Counter Top {self.k} Results: {spaceSavingCountTopK}")

        # bottom k words for each counter
        logging.info(f"\nBottom {self.k}  words for each counter")
        logging.info(f"Exact Counter Bottom {self.k} Results: {exactCountBottomK}")
        logging.info(f"Estimated Events for Fixed Probability Counter Bottom {self.k} Results: {estimatedFixedProbCountBottomK}")
        # logging.info(f"Space Saving Counter Bottom {self.k} Results: {spaceSavingCountBottomK}")

        # get counters statistics
        self.getStats(self.counters.exactCounter, exact=True)
        self.getStats(self.counters.fixedProbabilityCounter)
        self.getStatsSpaceSaving(self.counters.exactCounter, self.counters.spaceSavingCounter)

    def getStats(self, counter, exact=False):
        """
        Retrieve average values, mae and mre after some number of repetitions.
        """

        totalTime, totalEstimatedEvents, totalCountings, totalVocabSize, totalMeans, totalMinEvents, totalMaxEvents = 0, 0, 0, 0, 0, 0, 0
        totalWordsOccur = defaultdict(lambda: [])
        metricsPlot = [[], [], []]

        for rep in range(self.repetitions):
            start = time.time()
            wordsOccur = counter()
            totalTime += time.time() - start

            if not exact: # for fixed probability counter that uses random and can get different values mainly
                estimatedOccur = self.counters.estimate_events(wordsOccur)

                totalCountings += sum(wordsOccur.values())
                totalEstimatedEvents += sum(estimatedOccur.values())
                totalVocabSize += len(estimatedOccur)
                totalMeans += sum(estimatedOccur.values()) / len(estimatedOccur)
                totalMinEvents += min(estimatedOccur.values()) # to calculate mean after some number of repetitions of min and max number of occurences
                totalMaxEvents += max(estimatedOccur.values())

                merge_dicts(totalWordsOccur, estimatedOccur)

                # store data to calculate mae and mre and plot the errors
                repetition = rep + 1
                metricsPlot[0].append(repetition)
                metricsPlot[1].append(abs(self.totalEvents - (totalEstimatedEvents / repetition)) / self.totalEvents * 100)
                rel_errors = [abs(sum(occur) / repetition - self.exactWordOccur[word]) for word, occur in totalWordsOccur.items()]
                avg_rel_errors = sum(rel_errors) / len(rel_errors)
                metricsPlot[2].append(avg_rel_errors)

        avgTime = round(totalTime / self.repetitions, 5)
        globalInfo = [["Average Time (s)", avgTime], ["Vocabulary Size"], ["Number of Events"], ["Minimum"], ["Mean"], ["Maximum"]]
        headers = ["Measure", "Value"]

        if exact: # self to store values from exact stats and use it in later fixed probability stats
            self.exactWordOccur = wordsOccur
            self.exactTopkWords = self.counters.getTopkWords(wordsOccur, self.k)
            self.exactlessFrequentWords = self.counters.getLessFrequentWords(wordsOccur, self.k)
            self.totalEvents = sum(wordsOccur.values())
            self.vocabSize = len(wordsOccur)
            self.meanEvents = sum(wordsOccur.values()) / len(wordsOccur)
            self.minEvents = min(wordsOccur.values())
            self.maxEvents = max(wordsOccur.values())

            globalInfo[1].append(self.vocabSize)
            globalInfo[2].append(self.totalEvents)
            globalInfo[3].append(round(self.minEvents, 3))
            globalInfo[4].append(round(self.meanEvents, 3))
            globalInfo[5].append(round(self.maxEvents, 3))
        else:
            headers.extend(["Absolute Error", "Relative Error (%)"])

            # calculate mae and mre (%) metrics
            totalCountings = round(totalCountings / self.repetitions, 3)
            totalEstimatedEvents = round(totalEstimatedEvents / self.repetitions, 3)
            totalVocabSize = round(totalVocabSize / self.repetitions, 3)
            meanEvents = round(totalMeans / self.repetitions, 3)
            minEvents = round(totalMinEvents / self.repetitions, 3)
            maxEvents = round(totalMaxEvents / self.repetitions, 3)

            frequentTopk = most_frequent(totalWordsOccur, self.k)
            lessFrequentTopk = less_frequent(totalWordsOccur, self.k)

            maeEvents = abs(self.totalEvents - totalEstimatedEvents)
            mreEvents = abs(self.totalEvents - totalEstimatedEvents) / self.totalEvents * 100

            maeVocabSize = abs(self.vocabSize - totalVocabSize)
            mreVocabSize = abs(self.vocabSize - totalVocabSize) / self.vocabSize * 100

            maeMinEvents = abs(self.minEvents - minEvents)
            mreMinEvents = abs(self.minEvents - minEvents) / self.minEvents * 100

            maeMeanEvents = abs(self.meanEvents - meanEvents)
            mreMeanEvents = abs(self.meanEvents - meanEvents) / self.meanEvents * 100

            maeMaxEvents = abs(self.maxEvents - maxEvents)
            mreMaxEvents = abs(self.maxEvents - maxEvents) / self.maxEvents * 100
            
            globalInfo[0].extend(["-", "-"])
            globalInfo[1].extend([totalVocabSize, round(maeVocabSize, 3), round(mreVocabSize, 3)])
            globalInfo[2].extend([totalEstimatedEvents, round(maeEvents, 3), round(mreEvents, 3)])
            globalInfo[3].extend([minEvents, round(maeMinEvents, 3), round(mreMinEvents, 3)])
            globalInfo[4].extend([meanEvents, round(maeMeanEvents, 3), round(mreMeanEvents, 3)])
            globalInfo[5].extend([maxEvents, round(maeMaxEvents, 3), round(mreMaxEvents, 3)])

            filenameLanguage = self.filename.split('/')[-1].split('.')[0]
            resultsFile = os.path.join(self.resultsDir, f"{filenameLanguage}ResultsK{self.k}.txt")

            with open(resultsFile, 'w', encoding='utf-8') as f:
                f.write(f"Results of {self.filename}\n")
                f.write(tabulate(globalInfo, headers=headers))
                f.write(f"\n\nTop k={self.k} Most Frequent Words:\n")

                print(f"Results for {self.repetitions} repetition{'s' if self.repetitions != 1 else ''}:")
                print(f"Total Elapsed Time: {round(totalTime, 3)} s\nTotal Events Counted: {totalCountings}")
                print("\nAverage Results:")
                print(tabulate(globalInfo, headers=headers))

                # Top k most frequent words
                print(f"\nTop k={self.k} Most Frequent Words:")
                if exact:
                    exactHeaders = ["Word", "Occurrences"]
                    exactTopkTable = [[word, count] for word, count in self.exactTopkWords.items()]
                    
                    print(tabulate(exactTopkTable, headers=exactHeaders), "\n")
                    f.write(tabulate(exactTopkTable, headers=exactHeaders))
                    f.write("\n")
                    
                else:
                    relativePrecision, rightWords = 0, 0
                    exactTopk = list(self.exactTopkWords.keys())  # get top k words (keys) and convert into a list to iterate
                    
                    headers = ["Word", "Min", "Mean", "Max", "Mean Absolute Error (MAE)", "Mean Relative Error (MRE - %)"]
                    wordInfo = []
                    
                    for i, wordOccur in enumerate(frequentTopk.items()):
                        word, occur = wordOccur
                        meanOccur = sum(occur) / len(occur)
                        minOccur = min(occur)
                        maxOccur = max(occur)
                        mae = abs(self.exactWordOccur[word] - meanOccur)  # use mean occurrence of each word
                        mre = round(abs(self.exactWordOccur[word] - meanOccur) / self.exactWordOccur[word] * 100, 3)
                        
                        if self.repetitions == 1:
                            wordInfo.append([word, minOccur, meanOccur, maxOccur, mae, mre])
                        else:
                            headers.extend(["Variance", "Standard Deviation"])
                            wordVariance = variance(occur, meanOccur)
                            wordStdDeviation = sqrt(wordVariance)
                            
                            wordInfo.append([word, minOccur, meanOccur, maxOccur, mae, mre, wordVariance, wordStdDeviation])
                        
                        if word == exactTopk[i]:
                            rightWords += 1
                            relativePrecision += rightWords / (i + 1)
                    
                    print(tabulate(wordInfo, headers=headers))
                    f.write(tabulate(wordInfo, headers=headers))
                    f.write("\n")
                    
                    # average precision of top k words
                    avgRelativePrecision = relativePrecision / self.k * 100
                    TP = len([word for word in frequentTopk.keys() if word in self.exactTopkWords.keys()])
                    FP = self.k - TP
                    TN = self.vocabSize - self.k - FP
                    precision = TP / self.k * 100
                    accuracy = (TP + TN) / self.vocabSize * 100
                    
                    # recall not appropriate since it is evaluated for top n most frequent words
                    print(f"Accuracy: {accuracy:.2f} %")
                    print(f"Precision: {precision:.2f} %")
                    print(f"Average Precision (relative order): {avgRelativePrecision:.2f} %")
                    
                    f.write(f"\nAccuracy: {accuracy:.2f} %\n")
                    f.write(f"Precision: {precision:.2f} %\n")
                    f.write(f"Average Precision (relative order): {avgRelativePrecision:.2f} %\n")

                    relativeOrderAccuracyMostFrequent = self.compareRelativeOrder(self.exactTopkWords, lessFrequentTopk)
                    f.write(f"Relative Order Accuracy (most frequent): {relativeOrderAccuracyMostFrequent:.2f}%\n")

                    # plot mae and mre data
                    if self.repetitions > 1:
                        plt.plot(metricsPlot[0], metricsPlot[1], label="Total Events Relative Error")
                        plt.ylabel("Relative Error (%)")
                        plt.xlabel("Repetition")
                        plt.title(f"Relative Error for {counter.__name__} of {self.filename}")
                        plt.legend()
                        plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}RelativeErrorPlotMostFrequentWordsK{self.k}.png")
                        plt.savefig(plot_file)  # save the plot as image
                        plt.clf()
                        
                        plt.plot(metricsPlot[0], metricsPlot[2], label="Mean Relative Error")
                        plt.ylabel("Relative Error (%)")
                        plt.xlabel("Repetition")
                        plt.title(f"Mean Relative Error for {counter.__name__} of {self.filename}")
                        plt.legend()
                        plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}MeanRelativeErrorPlotMostFrequentWordsK{self.k}.png")
                        plt.savefig(plot_file)
                        plt.clf()

                # Bottom k least frequent words
                print(f"\nk={self.k} Less Frequent Words:")
                if exact:
                    exactHeaders = ["Word", "Occurrences"]
                    exactTopkTable = [[word, count] for word, count in self.exactTopkWords.items()]
                    
                    print(tabulate(exactTopkTable, headers=exactHeaders), "\n")
                    f.write(tabulate(exactTopkTable, headers=exactHeaders))
                    f.write("\n")
                    
                else:
                    relativePrecision, rightWords = 0, 0
                    exactTopk = list(self.exactTopkWords.keys())  # get top k words (keys) and convert into a list to iterate
                    
                    headers = ["Word", "Min", "Mean", "Max", "Mean Absolute Error (MAE)", "Mean Relative Error (MRE - %)"]
                    wordInfo = []
                    
                    for i, wordOccur in enumerate(lessFrequentTopk.items()):
                        word, occur = wordOccur
                        meanOccur = sum(occur) / len(occur)
                        minOccur = min(occur)
                        maxOccur = max(occur)
                        mae = abs(self.exactWordOccur[word] - meanOccur)  # use mean occurrence of each word
                        mre = round(abs(self.exactWordOccur[word] - meanOccur) / self.exactWordOccur[word] * 100, 3)
                        
                        if self.repetitions == 1:
                            wordInfo.append([word, minOccur, meanOccur, maxOccur, mae, mre])
                        else:
                            headers.extend(["Variance", "Standard Deviation"])
                            wordVariance = variance(occur, meanOccur)
                            wordStdDeviation = sqrt(wordVariance)
                            
                            wordInfo.append([word, minOccur, meanOccur, maxOccur, mae, mre, wordVariance, wordStdDeviation])
                        
                        if word == exactTopk[i]:
                            rightWords += 1
                            relativePrecision += rightWords / (i + 1)
                    
                    print(tabulate(wordInfo, headers=headers))
                    f.write(tabulate(wordInfo, headers=headers))
                    f.write("\n")
                    
                    # average precision of top k words
                    avgRelativePrecision = relativePrecision / self.k * 100
                    TP = len([word for word in lessFrequentTopk.keys() if word in self.exactTopkWords.keys()])
                    FP = self.k - TP
                    TN = self.vocabSize - self.k - FP
                    precision = TP / self.k * 100
                    accuracy = (TP + TN) / self.vocabSize * 100
                    
                    # recall not appropriate since it is evaluated for top n most frequent words
                    print(f"Accuracy: {accuracy:.2f} %")
                    print(f"Precision: {precision:.2f} %")
                    print(f"Average Precision (relative order): {avgRelativePrecision:.2f} %")
                    
                    f.write(f"\nAccuracy: {accuracy:.2f} %\n")
                    f.write(f"Precision: {precision:.2f} %\n")
                    f.write(f"Average Precision (relative order): {avgRelativePrecision:.2f} %\n")
                    
                    relativeOrderAccuracyLeastFrequent = self.compareRelativeOrder(self.exactlessFrequentWords, lessFrequentTopk)
                    f.write(f"Relative Order Accuracy (least frequent): {relativeOrderAccuracyLeastFrequent:.2f}%\n")

                    # plot mae and mre data
                    if self.repetitions > 1:
                        plt.plot(metricsPlot[0], metricsPlot[1], label="Total Events Relative Error")
                        plt.ylabel("Relative Error (%)")
                        plt.xlabel("Repetition")
                        plt.title(f"Relative Error for {counter.__name__} of {self.filename}")
                        plt.legend()
                        plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}RelativeErrorPlotLessFrequentWordsK{self.k}.png")
                        plt.savefig(plot_file)  # save the plot as image
                        plt.clf()
                        
                        plt.plot(metricsPlot[0], metricsPlot[2], label="Mean Relative Error")
                        plt.ylabel("Relative Error (%)")
                        plt.xlabel("Repetition")
                        plt.title(f"Mean Relative Error for {counter.__name__} of {self.filename}")
                        plt.legend()
                        plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}MeanRelativeErrorPlotLessFrequentWordsK{self.k}.png")
                        plt.savefig(plot_file)
                        plt.clf()

    def compareRelativeOrder(self, exactK, fixedProbK):
        """
        Compares the relative order of the most and less frequent k words between exact and fixed probability counters.
        """

        exactWords = list(exactK.keys())
        fixedProbWords = list(fixedProbK.keys())
        
        correctOrder = 0
        totalWords = min(len(exactWords), len(fixedProbWords))
        
        for i in range(totalWords):
            if exactWords[i] == fixedProbWords[i]:
                correctOrder += 1
        
        accuracy = (correctOrder / totalWords) * 100
        logging.info(f"Relative Order Accuracy: {accuracy:.2f}%")
        print(f"Relative Order Accuracy: {accuracy:.2f}%")
        
        return accuracy

    def getStatsSpaceSaving(self, exactCounter, spaceSavingCounter):
        print("\n"f"Comparing Space Saving Counter vs Exact Counter\n")

        exact = exactCounter()
        exactTopk = self.counters.getTopkWords(exact, self.k)

        spaceSaving = spaceSavingCounter()
        results = []
        results.append(f"Results for {self.filename}\n")
        results.append(f"Top k={self.k} Most Frequent Words Comparison between Exact and Space Saving Counter\n")
        
        for word in exactTopk:
            exactValue = exactTopk.get(word, 0)
            spaceSavingValue = spaceSaving.get(word, 0)
            accuracy = round(spaceSavingValue / exactValue * 100, 2) if exactValue > 0 else 0
            print("{:<20} -- Exact: {:<5} | Saving Space: {:<5} -- Acc: {:<4}".format(word, exactValue, spaceSavingValue, accuracy))
            results.append(f"{word:<20} -- Exact: {exactValue:<5} | Space Saving: {spaceSavingValue:<5} -- Acc: {accuracy:<4}")

        filenameLanguage = self.filename.split('/')[-1].split('.')[0]
        resultsFile = os.path.join(self.resultsDir, f"{filenameLanguage}SpaceSavingResultsK{self.k}.txt")

        with open(resultsFile, 'w', encoding='utf-8') as f:
            for line in results:
                f.write(line + '\n')

def main():
    logging.basicConfig(level=logging.INFO)

    kValues = [25, 50, 100, 250, 500]
    stories = ["texts/sherlockHolmesAdventuresEN.txt", "texts/sherlockHolmesMemoirsEN.txt", "texts/sherlockHolmesReturnEN.txt", "texts/grimmsFairyTalesEN.txt", "texts/heidiEN.txt", "texts/heidiDE.txt", "texts/heidiFI.txt"]
    # stories = ["texts/heidiFI.txt"]

    for filename in stories:

        language = filename[-6:-4] # last two words before file extension are the file language

        if language == "EN":
            language = "english"
        elif language == "DE":
            language = "german"
        else:
            language = "finnish"
        
        logging.info(f"Processing file: {filename} with language: {language}")

        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()

        if text.islower():
            logging.info("Text already processed.")
        else:

            # create an instance of the text processor class
            processor = textProcessor(filename, language)
            processor.processText()

        for k in kValues:
            mainTest = Main(filename, k)
            mainTest.testCounters()

if __name__ == "__main__":
    main()