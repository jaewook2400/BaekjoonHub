import sys
from collections import Counter
input_data = sys.stdin.read().split()
n = int(input_data[0])
m = int(input_data[n+1])
multiset = Counter(input_data[1:n+1])
print(" ".join([str(multiset[num]) if num in multiset else '0' for num in input_data[n+2:]]))