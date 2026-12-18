N = int(input())
sorted_array = []
for i in range(N):
    arr = list(map(int, input().split()))
    sorted_array.append(arr)
sorted_array.sort(key=lambda x: (x[1], x[0]))
for i in range(N):
    print(f"{sorted_array[i][0]} {sorted_array[i][1]}")