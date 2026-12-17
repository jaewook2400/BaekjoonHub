a, b = input().split()
before = int(a)*60 + int(b)
after = before + int(input())

print(after // 60 % 24, after % 60)