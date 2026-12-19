import sys
n = int(input())
st = []
for i in range(n):
    temp_arr = sys.stdin.readline().split()
    if temp_arr[0] == '1':
        st.append(temp_arr[1])
    elif temp_arr[0] == '2':
        print(st.pop() if st else '-1')
    elif temp_arr[0] == '3':
        print(len(st))
    elif temp_arr[0] == '4':
        print('1' if not st else '0')
    elif temp_arr[0] == '5':
        print(st[-1] if st else '-1')
    else:
        print("error")