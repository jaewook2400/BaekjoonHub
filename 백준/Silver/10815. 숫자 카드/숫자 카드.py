import sys
input()
d = {i: True for i in sys.stdin.readline().split()}
n = int(input())
ans = ['0'] * n
for i, word in enumerate(sys.stdin.read().split()):
    if d.get(word):
        ans[i] = '1'
print(" ".join(ans))