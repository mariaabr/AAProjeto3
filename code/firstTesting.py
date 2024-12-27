# main.py
import logging
import sys
from counters import CountersCalculation

class Main:
    def __init__(self, filename, k, theresold=None):
        self.filename = filename
        self.k = k
        self.theresold = theresold

    def test_counters(self):
        # Create an instance of the counters calculation class
        counters = CountersCalculation(self.filename, self.k, self.theresold)

        # Test Exact Counter
        logging.info("Testing Exact Counter...")
        exact_counts = counters.exactCounter()
        logging.info(f"Exact Counter Results: {exact_counts}")

        # Test Fixed Probability Counter
        logging.info("Testing Fixed Probability Counter...")
        fixed_prob_counts = counters.fixedProbabilityCounter()
        logging.info(f"Fixed Probability Counter Results: {fixed_prob_counts}")
        
        # Estimate the events (for Fixed Probability Counter)
        counters.estimate_events()
        logging.info(f"Estimated Events for Fixed Probability Counter: {counters.estimatedOccurFp}")

        # Test Saving Space Counter
        logging.info("Testing Saving Space Counter...")
        saving_space_counts = counters.savingSpaceCounter()
        logging.info(f"Saving Space Counter Results: {saving_space_counts}")

# Main Function for Testing
def main():
    logging.basicConfig(level=logging.INFO)

    # Define file path and other parameters
    filename = "texts/firstTest.txt"  # Adjust the path to the file
    k = 5  # Space-saving counter parameter, e.g., track top 5 letters
    theresold = 1  # Placeholder for any threshold, adjust based on your context

    # Create an instance of the Main class and test counters
    main_test = Main(filename, k, theresold)
    main_test.test_counters()

if __name__ == "__main__":
    main()