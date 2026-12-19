import sys
input_data = sys.stdin.read().split()
n = int(input_data[0])
m = {i:key for i, key in enumerate(input_data[2:n+2], start=1)}
reversed_m = {key:i for i, key in enumerate(input_data[2:n+2], start=1)} 
for query in input_data[n+2:]:
    if query[0].isdigit():
        print(m[int(query)])
    else:
        print(reversed_m[query])