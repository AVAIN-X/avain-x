import hashlib, json

records = ["DENY pay $48,200", "ALLOW read invoice"]
prev = "0" * 64

with open("log.jsonl", "w") as f:
    for text in records:
        h = hashlib.sha256((prev + text).encode()).hexdigest()
        f.write(json.dumps({"text": text, "prev": prev, "hash": h}) + "\n")
        prev = h
