N = int(input())

for i in range(1, N+1):
    a, b = input().split()
    print(f"Case #{i}: {a} + {b} = {int(a)+int(b)}")