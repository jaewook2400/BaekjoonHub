import sys
input_value = sys.stdin.read().split()
st = []
for val in input_value[1:]:
    if val == '0' and st:
        st.pop()
    else:
        st.append(int(val))
print(sum(st))