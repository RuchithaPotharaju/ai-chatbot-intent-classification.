# Rebuilt projects: read this first

These are fresh implementations of your two lost projects. They are NOT your original code.

Before putting them on GitHub:
1. Read every file and be able to explain each function in an interview. Run both programs yourself.
2. Be honest in the repo README: add the line "Rebuilt in December 2026 after the original 2024 code was lost."
3. Change the content to make it yours (new intents and replies in `intents.json`, a different site or fields in the scraper).
4. Write your own 20-30 test sentences for the chatbot; the 16 included were written by the same person as the training data, so a perfect score there proves little.
5. Update the resume dates to match (see the reply in chat).

Known limitations (put these in your READMEs):
- Chatbot: trained on only 10 examples per intent. Off-topic questions can be wrongly matched to an intent (for example "what is the capital of france" matched "fees").
- Scraper: tested offline on sample HTML with two layouts; it has not been run against the live site from this environment. Run `python scraper.py` yourself and check books.csv.
