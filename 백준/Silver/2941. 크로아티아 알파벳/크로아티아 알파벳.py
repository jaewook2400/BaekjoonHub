code = ["c=", "c-", "dz=", "d-", "lj", "nj", "s=", "z="]
ans = 0
str = input()
for s in code:
    if s in str:
        ans += str.count(s)
        str = str.replace(s, " ")
str = str.replace(" ", "")
print(ans + len(str))