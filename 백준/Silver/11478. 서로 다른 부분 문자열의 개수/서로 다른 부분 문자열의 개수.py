s = input()
n = len(s)
s2 = set()
for i in range(0, n):
    for j in range(0, n-i):
        letter = s[j:j+i+1]
        s2.add(letter)
print(len(s2))