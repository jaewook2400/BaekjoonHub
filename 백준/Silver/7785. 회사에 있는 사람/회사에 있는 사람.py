import sys
input_data = sys.stdin.read().split()
n = int(input_data[0])
s = set()
for i in range(1, 2*n, 2):
    if input_data[i+1] == "enter":
        s.add(input_data[i])
    else:
        s.remove(input_data[i])
print("\n".join(sorted(s, reverse=True)))