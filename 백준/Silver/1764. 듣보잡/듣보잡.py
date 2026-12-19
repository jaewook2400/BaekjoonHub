import sys
input_data = sys.stdin.read().split()
n = int(input_data[0])
not_hear = set(input_data[2:n+2])
not_seen = set(input_data[n+2:])
dbojob = set()
for p in not_seen:
    if p in not_hear:
        dbojob.add(p)
print(len(dbojob), "\n".join(sorted(dbojob)), sep="\n")