n = int(input())
nums_org = list(map(int, input().split()))
nums = sorted(nums_org)
idx = -1
cur = int(1e9)
m = {}
for i in range(n):
    if nums[i] != cur:
        idx += 1
        cur = nums[i]
    m[nums[i]] = str(idx)
    
for i in range(n):
    nums_org[i] = m[nums_org[i]]

print(" ".join(nums_org))