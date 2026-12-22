import hashlib, json

prev = "0" * 64
with open("log.jsonl") as f:
    for number, line in enumerate(f, 1):
        r = json.loads(line)
        h = hashlib.sha256((prev + r["text"]).encode()).hexdigest()
        if r["prev"] != prev or r["hash"] != h:
            print("TAMPERED at record", number)
            break
        prev = h
    else:
        print("Chain is consistent")
