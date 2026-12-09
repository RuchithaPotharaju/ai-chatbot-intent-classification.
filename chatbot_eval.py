"""
Chatbot intent-accuracy check.

1. Open chatbot_eval.py and change the import below to YOUR chatbot's
   prediction function (it must take a text string and return an intent name).
2. Create test_cases.csv with two columns: text,expected_intent
   (write 20-30 sentences you did NOT use for training, 2-3 per intent).
3. Run:  python chatbot_eval.py test_cases.csv
"""
import csv
import sys
from collections import defaultdict

# ---- CHANGE THIS LINE to match your project ----
from chatbot import predict_intent   # e.g. a function in your own chatbot.py
# -------------------------------------------------


def main(path):
    total, correct = 0, 0
    per_intent = defaultdict(lambda: [0, 0])  # intent -> [correct, total]
    wrong = []

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            text, expected = row["text"], row["expected_intent"].strip()
            predicted = str(predict_intent(text)).strip()
            total += 1
            per_intent[expected][1] += 1
            if predicted == expected:
                correct += 1
                per_intent[expected][0] += 1
            else:
                wrong.append((text, expected, predicted))

    if total == 0:
        sys.exit("No test cases found in the file.")

    print(f"\nOverall: {correct}/{total} correct = {correct / total:.1%}\n")
    print("Per intent:")
    for intent, (c, t) in sorted(per_intent.items()):
        print(f"  {intent:<25} {c}/{t}  ({c / t:.0%})")

    print(f"\nMisclassified ({len(wrong)}):")
    for text, exp, pred in wrong:
        print(f'  "{text}"  expected={exp}  got={pred}')

    # Simple data-quality / bias check: are some intents barely tested?
    thin = [i for i, (_, t) in per_intent.items() if t < 2]
    if thin:
        print(f"\nWarning: fewer than 2 test sentences for: {', '.join(thin)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python chatbot_eval.py test_cases.csv")
    main(sys.argv[1])
