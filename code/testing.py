from math import sqrt
import os
from statistics import mean
from collections import defaultdict
import logging
import time
from counters import CountersCalculation
import matplotlib.pyplot as plt
from utils import merge_dicts, most_frequent, variance
from tabulate import tabulate
from processText import textProcessor

class Main:
    def __init__(self, filename, repetitions=1000, k=10, theresold=7e-2):  # 7% of error
        self.filename = filename
        self.repetitions = repetitions
        self.k = k
        self.theresold = theresold

        self.resultsDir = "results"
        self.plotsDir = os.path.join(self.resultsDir, "plots")
        os.makedirs(self.resultsDir, exist_ok=True)
        os.makedirs(self.plotsDir, exist_ok=True)

        # create an instance of the counters calculation class
        self.counters = CountersCalculation(self.filename, self.k, self.theresold)

    def testCounters(self):
        """
        Tests the three different counters and retrieves the occurences of each letter,
        the top k letters and the statistics like averages values, mae and mre.
        """

        # exact counter
        logging.info("Testing Exact Counter...")
        exactCounts = self.counters.exactCounter()
        logging.info(f"Exact Counter Results: {exactCounts}")
        exactCountTop10 = self.counters.getTopkLetters(exactCounts, self.k)

        # fixed probability counter with 1/4
        logging.info("Testing Fixed Probability Counter 1/4...")
        fixedProbCounts = self.counters.fixedProbabilityCounter()
        logging.info(f"Fixed Probability Counter 1/4 Results: {fixedProbCounts}")
        
        # estimate the events (for fixed probability counter)
        estimatedOccurFp = self.counters.estimate_events(fixedProbCounts)
        logging.info(f"Estimated Events for Fixed Probability Counter: {estimatedOccurFp}")
        estimatedFixedPropCountTop10 = self.counters.getTopkLetters(estimatedOccurFp, self.k)

        # space saving counter
        logging.info("Testing Space Saving Counter...")
        spaceSavingCounts = self.counters.spaceSavingCounter()
        logging.info(f"Space Saving Counter Results: {spaceSavingCounts}")
        spaceSavingCountTop10 = self.counters.getTopkLetters(spaceSavingCounts, self.k)

        # top 10 letters for each counter
        logging.info(f"\nTop 10 letters for each counter")
        logging.info(f"Exact Counter Top 10 Results: {exactCountTop10}")
        logging.info(f"Estimated Events for Fixed Probability Counter Top 10 Results: {estimatedFixedPropCountTop10}")
        logging.info(f"Space Saving Counter Top 10 Results: {spaceSavingCountTop10}")

        # get counters statistics
        self.getStats(self.counters.exactCounter, exact=True)
        self.getStats(self.counters.fixedProbabilityCounter)
        self.getStatsSpaceSaving(self.counters.exactCounter, self.counters.spaceSavingCounter)

    def getStats(self, counter, exact=False):
        """
        Retrieve average values, mae and mre after some number of repetitions.
        """
        
        totalTime, totalEstimatedEvents, totalCountings, totalAlphaSize, totalMeans, totalMinEvents, totalMaxEvents = 0, 0, 0, 0, 0, 0, 0
        totalLettersOccur = defaultdict(lambda: [])
        metricsPlot = [[], [], []]

        for rep in range(self.repetitions):

            start = time.time()
            lettersOccur = counter()
            totalTime += time.time() - start

            if not exact: # for fixed probability counter that uses random and can get different values mainly
                estimatedOccur = self.counters.estimate_events(lettersOccur)

                totalCountings += sum(lettersOccur.values())
                totalEstimatedEvents += sum(estimatedOccur.values())
                totalAlphaSize += len(estimatedOccur)
                totalMeans += sum(estimatedOccur.values()) / len(estimatedOccur)
                totalMinEvents += min(estimatedOccur.values()) # to calculate mean after some number of repetitions of min and max number of occurences
                totalMaxEvents += max(estimatedOccur.values())
                
                merge_dicts(totalLettersOccur, estimatedOccur) # grouping the results of several repetitions

                # store data to calculate mae and mre and plot the errors
                repetition = rep + 1
                metricsPlot[0].append(repetition)
                metricsPlot[1].append(abs(self.totalEvents - (totalEstimatedEvents / repetition)) / self.totalEvents * 100)
                rel_errors = [abs(sum(occur) / repetition - self.exactLetterOccur[letter]) for letter, occur in totalLettersOccur.items()]
                avg_rel_errors = sum(rel_errors) / len(rel_errors)
                metricsPlot[2].append(avg_rel_errors)

        avgTime = round(totalTime / self.repetitions, 5)
        globalInfo = [["Average Time (s)", avgTime], ["Alphabet Size"], ["Number of Events"], ["Minimum"], ["Mean"], ["Maximum"]]
        headers = ["Measure", "Value"]

        if exact: # self to store values from exact stats and use it in later fixed probability stats
            self.exactLetterOccur = lettersOccur
            self.exactTopkLetters = self.counters.getTopkLetters(lettersOccur, self.k)
            self.totalEvents = sum(lettersOccur.values())
            self.alphaSize = len(lettersOccur)
            self.meanEvents = sum(lettersOccur.values()) / len(lettersOccur)
            self.minEvents = min(lettersOccur.values())
            self.maxEvents = max(lettersOccur.values())

            globalInfo[1].append(self.alphaSize)
            globalInfo[2].append(self.totalEvents)
            globalInfo[3].append(round(self.minEvents, 3))
            globalInfo[4].append(round(self.meanEvents, 3))
            globalInfo[5].append(round(self.maxEvents, 3))
        else:   
            headers.extend(["Absolute Error", "Relative Error (%)"])

            totalCountings = round(totalCountings / self.repetitions, 3)
            totalEstimatedEvents = round(totalEstimatedEvents / self.repetitions, 3)
            totalAlphaSize = round(totalAlphaSize / self.repetitions, 3)
            meanEvents = round(totalMeans / self.repetitions, 3)
            minEvents = round(totalMinEvents / self.repetitions, 3)
            maxEvents = round(totalMaxEvents / self.repetitions, 3)

            frequentTopk = most_frequent(totalLettersOccur, self.k)

            # mae and mre (%)
            maeAlphaSize = abs(self.alphaSize - totalAlphaSize)
            mreAlphaSize = abs(self.alphaSize - totalAlphaSize) / self.alphaSize * 100

            maeEvents = abs(self.totalEvents - totalEstimatedEvents)
            mreEvents = abs(self.totalEvents - totalEstimatedEvents) / self.totalEvents * 100

            maeMinEvents = abs(self.minEvents - minEvents)
            mreMinEvents = abs(self.minEvents - minEvents) / self.minEvents * 100

            maeMeanEvents = abs(self.meanEvents - meanEvents)
            mreMeanEvents = abs(self.meanEvents - meanEvents) / self.meanEvents * 100

            maeMaxEvents = abs(self.maxEvents - maxEvents)
            mreMaxEvents = abs(self.maxEvents - maxEvents) / self.maxEvents * 100

            globalInfo[0].extend(['-', '-'])
            globalInfo[1].extend([totalAlphaSize, round(maeAlphaSize, 3), round(mreAlphaSize, 3)])
            globalInfo[2].extend([totalEstimatedEvents, round(maeEvents, 3), round(mreEvents, 3)])
            globalInfo[3].extend([minEvents, round(maeMinEvents, 3), round(mreMinEvents, 3)])
            globalInfo[4].extend([meanEvents, round(maeMeanEvents, 3), round(mreMeanEvents, 3)])
            globalInfo[5].extend([maxEvents, round(maeMaxEvents, 3), round(mreMaxEvents, 3)])
        
        filenameLanguage = self.filename.split('/')[-1].split('.')[0]
        resultsFile = os.path.join(self.resultsDir, f"{filenameLanguage}Results.txt")
        
        with open(resultsFile, 'w', encoding='utf-8') as f:
            f.write(f"Results for {self.filename}\n")
            f.write(tabulate(globalInfo, headers=headers))
            f.write(f"\n\nTop k={self.k} Most Frequent Letters:\n")

            print(f"Results for {self.repetitions} repetition{'s' if self.repetitions != 1 else ''}:")
            print(f"Total Elapsed Time: {round(totalTime, 3)} s\nTotal Events Counted: {totalCountings}")
            print("\nAverage Results:")
            print(tabulate(globalInfo, headers=headers))

            print(f"\nTop k={self.k} Most Frequent Letters:")

            if exact:
                exactHeaders = ["Letter", "Occurencees"]
                exactTopkTable = [[letter, count] for letter, count in self.exactTopkLetters.items()]
                
                print(tabulate(exactTopkTable, headers=exactHeaders), "\n")
                f.write(tabulate(exactTopkTable, headers=exactHeaders))
                f.write("\n")
                
            else:
                relativePrecision, rightLetters = 0, 0
                exactTopk = list(self.exactTopkLetters.keys()) # get top k letters (keys) and convert into list to iterate

                headers = ["Letter", "Min", "Mean", "Max", "Mean Absolute Error (MAE)", "Mean Relative Error (MRE - %)"]
                letterInfo = []

                for i, letterOccur in enumerate(frequentTopk.items()):
                    letter, occur = letterOccur
                    meanOccur = sum(occur) / len(occur)
                    minOccur = min(occur)
                    maxOccur = max(occur)
                    mae = abs(self.exactLetterOccur[letter] - meanOccur) # use mean occur of each letter
                    mre = round(abs(self.exactLetterOccur[letter] - meanOccur) / self.exactLetterOccur[letter] * 100, 3)

                    if self.repetitions == 1:
                        letterInfo.append([letter, minOccur, meanOccur, maxOccur, mae, mre])
                    else:
                        headers.extend(["Variance", "Standard Deviation"])
                        letterVariance = variance(occur, meanOccur)
                        letterStdDeviation = sqrt(letterVariance)

                        letterInfo.append([letter, minOccur, meanOccur, maxOccur, mae, mre, letterVariance, letterStdDeviation])

                    if letter == exactTopk[i]:
                        rightLetters += 1
                        relativePrecision += rightLetters / (i + 1)

                print(tabulate(letterInfo, headers=headers))
                f.write(tabulate(letterInfo, headers=headers))
                f.write("\n")
                
                # average precision of top k letters
                avgRelativePrecision = relativePrecision / self.k * 100
                TP = len([letter for letter in frequentTopk.keys() if letter in self.exactTopkLetters.keys()])
                FP = self.k - TP
                TN = self.alphaSize - self.k - FP
                precision = TP / self.k * 100
                accuracy = (TP + TN) / self.alphaSize * 100

                # recall not appropriate since it is evaluated top n most frequent letters
                print(f"Accuracy: {accuracy:.2f} %")
                print(f"Precision: {precision:.2f} %")
                print(f"Average Precision (relative order): {avgRelativePrecision:.2f} %")

                f.write(f"\nAccuracy: {accuracy:.2f} %\n")
                f.write(f"Precision: {precision:.2f} %\n")
                f.write(f"Average Precision (relative order): {avgRelativePrecision:.2f} %\n")
        

                # plot mae and mre data
                if self.repetitions > 1:
                    plt.plot(metricsPlot[0], metricsPlot[1], label="Total Events Relative Error")
                    plt.ylabel("Relative Error (%)")
                    plt.xlabel("Repetition")
                    plt.title(f"Relative Error for {counter.__name__} of {self.filename}")
                    plt.legend()
                    plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}_relativeErrorPlot.png")
                    plt.savefig(plot_file) # save the plot as image
                    plt.clf()

                    plt.plot(metricsPlot[0], metricsPlot[2], label="Mean Relative Error")
                    plt.ylabel("Relative Error (%)")
                    plt.xlabel("Repetition")
                    plt.title(f"Mean Relative Error for {counter.__name__} of {self.filename}")
                    plt.legend()
                    plot_file = os.path.join(self.plotsDir, f"{filenameLanguage}_meanRelativeErrorPlot.png")
                    plt.savefig(plot_file)
                    plt.clf()

    def getStatsSpaceSaving(self, exactCounter, spaceSavingCounter):
        print("\n"f"Comparing Space Saving Counter vs Exact Counter\n")

        # exact count of top k letters
        exact = exactCounter()
        exactTopk = self.counters.getTopkLetters(exact)

        # space saving counter
        spaceSaving = spaceSavingCounter()

        results = []
        results.append(f"Results for {self.filename}\n")
        results.append(f"Top k={self.k} Most Frequent Letters Comparison between Exact and Space Saving Counter\n")
        

        # compare exact count with the space saving results
        for letter in exactTopk:
            exactValue = exactTopk.get(letter, 0) # avoid keyerror if letter doesnt exist in the space saving count
            spaceSavingValue = spaceSaving.get(letter, 0)
            
            # calculate percentual precision
            if exactValue > 0:
                accuracy = round(spaceSavingValue / exactValue * 100, 2)
            else:
                accuracy = 0  # avoid division by zero
            
            print("{:<20} -- Exact: {:<5} | Saving Space: {:<5} -- Acc: {:<4}".format(letter, exactValue, spaceSavingValue, accuracy))
            results.append(f"{letter:<20} -- Exact: {exactValue:<5} | Saving Space: {spaceSavingValue:<5} -- Acc: {accuracy:<4}")

        # write results to file
        filenameLanguage = self.filename.split('/')[-1].split('.')[0]
        resultsFile = os.path.join(self.resultsDir, f"{filenameLanguage}SpaceSavingResultsk{self.k}.txt")
        
        with open(resultsFile, 'w', encoding='utf-8') as f:
            for line in results:
                f.write(line + '\n')

def main():
    logging.basicConfig(level=logging.INFO)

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

        mainTest = Main(filename)
        mainTest.testCounters()

if __name__ == "__main__":
    main()