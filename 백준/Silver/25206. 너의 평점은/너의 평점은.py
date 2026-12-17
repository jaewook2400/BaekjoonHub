import sys
sum = 0.0
cnt = 0.0
m = {"A+": 4.5, "A0": 4.0, "B+": 3.5, "B0": 3.0, "C+": 2.5, "C0": 2.0, "D+": 1.5, "D0": 1.0}
for line in sys.stdin:
    name, num, grade = line.split()
    if grade == "F":
        cnt += float(num)
    elif grade == "P":
        continue
    else:
        cnt += float(num)
        sum += float(num) * float(m[grade])
print(sum / cnt)