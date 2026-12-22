import sys
input_data = sys.stdin.read().split()
n = int(input_data[0])
cur_line = list(map(int, input_data[n:0:-1]))
space = []

idx = 1
while(cur_line):
    if space and space[-1] == idx:
        space.pop()
        idx += 1
        continue
    temp = cur_line.pop()
    if temp != idx:
        space.append(temp)
    else:
        idx += 1

if space == sorted(space, reverse=True):
    print("Nice")
else:
    print("Sad")