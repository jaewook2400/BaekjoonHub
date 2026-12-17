N = int(input())

for i in range(1, N+1):
    # 한 줄에 i개씩 print. 1부터 N까지
    별앞공백수 = N - i
    별수 = 2 * (i - 1) + 1
    print(f"{" " * 별앞공백수}{"*" * 별수}")

for j in range(N-1, 0, -1):
    # 한 줄에 j개씩 print. N-1부터 1까지
    별앞공백수 = N - j
    별수 = 2 * (j - 1) + 1
    print(f"{" " * 별앞공백수}{"*" * 별수}")