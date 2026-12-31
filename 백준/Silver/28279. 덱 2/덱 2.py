import sys
from collections import deque

input_data = sys.stdin.read().split()

idx = 1
count = 0
q = deque()
while count < int(input_data[0]):
    if input_data[idx] == '1':
        q.appendleft(input_data[idx+1])
        idx += 1
    elif input_data[idx] == '2':
        q.append(input_data[idx+1])
        idx += 1
    elif input_data[idx] == '3':
        print(q.popleft() if q else -1)
    elif input_data[idx] == '4':
        print(q.pop() if q else -1)
    elif input_data[idx] == '5':
        print(len(q))
    elif input_data[idx] == '6':
        print(0 if q else 1)
    elif input_data[idx] == '7':
        print(q[0] if q else -1)
    elif input_data[idx] == '8':
        print(q[-1] if q else -1)
    else:
        print("ERROR")
    idx += 1
    count += 1