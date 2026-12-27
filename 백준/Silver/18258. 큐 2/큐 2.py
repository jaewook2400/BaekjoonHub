import sys
from collections import deque
input_value = sys.stdin.readlines()
q = deque()
result = []
for cmd in input_value[1:]:
    word = cmd.split()[0]
    if word == "push":
        q.append(cmd.split()[1])
    elif word == "pop":
        result.append(q.popleft()) if q else result.append("-1")
    elif word == "front":
        result.append(q[0]) if q else result.append("-1")
    elif word == "back":
        result.append(q[-1]) if q else result.append("-1")
    elif word == "size":
        result.append(str(len(q)))
    elif word == "empty":
        result.append("0") if q else result.append("1")
    else:
        result.append("Err")

print("\n".join(result))