from collections import deque
lst = list(input().split())
n, k = int(lst[0]), int(lst[1])
q = deque(range(1, n+1))
ans = []
while(q):
    q.rotate(1-k)
    ans.append(str(q.popleft()))
print("<" + ", ".join(ans) + ">")