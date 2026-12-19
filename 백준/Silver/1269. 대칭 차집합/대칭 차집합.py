import sys
input_data = sys.stdin.read().split()
n = int(input_data[0])
a = set(input_data[2:n+2])
b = set(input_data[n+2:])
intersect = a.intersection(b)
print(len(a) + len(b) - 2*len(intersect))