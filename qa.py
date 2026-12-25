from openai import BadRequestError, OpenAI
from pathlib import Path
import re

POLICIES_DIR = Path(__file__).parent / "policies"
STOP_WORDS = {"a", "an", "the", "how", "does", "is", "to", "i", "my", "it"}


def get_keywords(text):
    synonyms = {
        "shipment": "parcel",
        "shattered": "damaged",
    }

    words = set(re.findall(r"[a-z0-9]+", text.lower())) - STOP_WORDS
    return {synonyms.get(word, word) for word in words}


def load_chunks():
    chunks = []

    for path in sorted(POLICIES_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")

        for paragraph in re.split(r"\n\s*\n", text):
            if paragraph.strip():
                chunks.append({
                    "source": path.name,
                    "text": paragraph.strip(),
                })

    return chunks


def retrieve(question, chunks, limit=3):
    question_words = get_keywords(question)
    matches = []

    for chunk in chunks:
        matching_words = question_words & get_keywords(chunk["text"])
        if matching_words:
            matches.append({
                **chunk,
                "score": len(matching_words),
            })

    matches.sort(key=lambda match: match["score"], reverse=True)
    return matches[:limit]

def generate_answer(question, results):
    if not results:
        return "I couldn't find the answer in the available policies."

    context = "\n\n".join(
        f"Source: {result['source']}\n{result['text']}"
        for result in results
    )

    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer using only the supplied policy passages. "
                    "If the answer is missing, say the policies don't specify it. "
                    "If the passages support the answer, cite the source filename."
                ),
            },
            {
                "role": "user",
                "content": f"Policy passages:\n{context}\n\nQuestion: {question}",
            },
        ],
    )

    return response.choices[0].message.content
if __name__ == "__main__":
    chunks = load_chunks()
    print(f"Total chunks: {len(chunks)}")

    question = input("Ask a question: ")
    results = retrieve(question, chunks)

    for result in results:
        print(f"\nScore: {result['score']} | Source: {result['source']}")
        print(result["text"])

    try:
        print("\nAnswer:", generate_answer(question, results))
    except BadRequestError as error:
        print("API response:", error.response.text)