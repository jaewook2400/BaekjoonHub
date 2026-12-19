import sys
input_data = sys.stdin.read().split()
n, m = int(input_data[0]), int(input_data[1])
s = set(input_data[2:n+2])
ans = 0
for word in input_data[n+2:]:
    if word in s:
        ans += 1 
print(ans)