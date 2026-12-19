import sys
input_value = sys.stdin.read().split()
out = []
for s in input_value[1:]:
    st = []
    res = "YES"
    for char in s:
        if char == ")" and not st:
            res = "NO"
            break
        else:
            st.append(char) if char == "(" else st.pop()
    out.append("NO") if res == "NO" or st else out.append("YES")
print("\n".join(out))