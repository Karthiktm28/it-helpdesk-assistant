import json, logging, math, os, re
from collections import Counter
from pathlib import Path

log = logging.getLogger("helpdesk")
log.setLevel(logging.INFO)
DOCS = Path(__file__).resolve().parent.parent / "docs"
STOP = set("a an and are be can do does how i if in is it my not of on or the to what with".split())
UNKNOWN = "I don't know. Please raise a ticket with IT."

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def search(question, min_score=1.0):
    """Return (name, text) of the best matching document, or None."""
    docs = {p.name: p.read_text() for p in sorted(DOCS.glob("*.md"))}
    bags = {n: Counter(words(t)) for n, t in docs.items()}
    def score(name):
        total = 0.0
        for w in set(words(question)):
            found = sum(w in b for b in bags.values())
            if found and w in bags[name]:
                total += math.log(1 + len(bags) / found)
        return total
    best = max(docs, key=score, default=None)
    return (best, docs[best]) if best and score(best) >= min_score else None

def generate(question, context):
    model = os.getenv("MODEL_ID")
    if not model:  # no AI model set: show the document itself
        return context
    import boto3
    reply = boto3.client("bedrock-runtime").converse(
        modelId=model,
        system=[{"text": f"Answer only from the document. If it does not answer, say: {UNKNOWN}"}],
        messages=[{"role": "user", "content": [{"text": f"Document:\n{context}\n\nQuestion: {question}"}]}],
        inferenceConfig={"maxTokens": 300},
    )
    return reply["output"]["message"]["content"][0]["text"]

def answer(question):
    hit = search(question)
    log.info(json.dumps({"question": question, "source": hit[0] if hit else None}))
    if not hit:
        return {"answer": UNKNOWN, "source": None}
    return {"answer": generate(question, hit[1]), "source": hit[0]}

def handler(event, context):
    try:
        question = json.loads(event.get("body") or "{}")["question"].strip()
        assert 0 < len(question) <= 500
    except Exception:
        return {"statusCode": 400, "body": json.dumps({"error": "Send JSON with a 'question' (1-500 characters)."})}
    return {"statusCode": 200, "body": json.dumps(answer(question))}

if __name__ == "__main__":
    print(answer(input("Question: "))["answer"])