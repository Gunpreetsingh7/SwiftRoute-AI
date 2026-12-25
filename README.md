# SwiftRoute Support Assistant

Ask about parcel delivery, returns or damage claims, then inspect the exact policy paragraphs behind the answer. SwiftRoute pairs a small Python keyword retriever with GPT-4.1 mini and a Streamlit interface.

## Try a question

| Ask | Evidence to look for | Source |
| --- | --- | --- |
| How long does express delivery take? | 1–2 business days after dispatch | [Delivery](policies/delivery.txt) |
| How do I request a return pickup? | Request within 7 calendar days of delivery using the original tracking ID | [Returns](policies/returns.txt) |
| How do I report a damaged parcel? | Report through the support portal within 48 hours of delivery | [Damage claims](policies/damage_claims.txt) |

These examples summarize the sample policies. Model wording may vary. Open **Retrieved policy passages** to check the evidence.

## Run locally

Use Python 3.12 and run these commands from the project folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

The tests run without a key. To generate live answers, set `OPENAI_API_KEY` in the environment that launches the app. In macOS zsh, enter the key at the hidden prompt.

```zsh
read -s "OPENAI_API_KEY?OpenAI API key: "
export OPENAI_API_KEY
python -m streamlit run app.py
```

For the terminal version, run `python qa.py` in the same environment. Questions and retrieved policy text are sent to OpenAI for generation. API usage may incur charges. Use sample questions and keep credentials out of source files.

## How retrieval works

1. [qa.py](qa.py) reads three text files and splits them at blank lines into seven passages. Each passage retains its source filename.
2. The retriever lowercases text, removes common words and maps two synonyms, including “shipment” to “parcel”.
3. Each distinct shared keyword scores one point. The three highest positive scores are selected, with ties resolved in document order. If there are no matches, the app returns a fallback without calling the model.
4. The model receives the question and selected passages. The prompt asks for a filename citation and an explicit acknowledgement when evidence is missing.
5. [app.py](app.py) remembers one previous question per session. It adds that question to the next query when the message is short, contains certain pronouns or starts with a follow-up phrase.

## Checks and limits

[test_qa.py](test_qa.py) checks document loading, synonyms, ranking, score limits, the no-match fallback and prompt construction. Model calls are mocked. These tests do not measure live answer accuracy.

Keyword overlap is easy to inspect but can miss paraphrases or retrieve unrelated passages. Short questions can inherit the wrong context after a topic change. Citations are requested in the prompt and are not automatically verified. The assistant explains policies only. It has no access to live parcel tracking or customer accounts.
