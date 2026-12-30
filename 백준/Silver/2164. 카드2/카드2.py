from collections import deque
n = int(input())

q = deque(range(1, n+1))
while(q):
    if len(q) == 1:
        ans = q[0]
        break
    q.popleft()
    if len(q) == 1:
        ans = q.popleft()
        break
    q.append(q.popleft())
print(ans)