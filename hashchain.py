import hashlib
prev = "0" * 64
first = hashlib.sha256((prev + "DENY pay $48,200").encode()).hexdigest()
second = hashlib.sha256((first + "ALLOW read invoice").encode()).hexdigest()
print(first)
print(second)
