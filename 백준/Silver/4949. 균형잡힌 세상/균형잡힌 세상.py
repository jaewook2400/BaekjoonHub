import sys
lines = sys.stdin.read().splitlines()
mapping = {"(": ")", ")": "(", "[": "]", "]":"["}
out = []
for line in lines:
    if line == ".":
        break
    st = []
    for s in line:
        if s == "(" or s == "[":
            st.append(s)
        elif s == ")" or s == "]":
            if(st and st[-1] == mapping[s]):
                st.pop()
            else:
                out.append("no")
                break
        elif s == ".":
            if not st:
                out.append("yes")
            else:
                out.append("no")
print("\n".join(out))