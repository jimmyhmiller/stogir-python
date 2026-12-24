"""The first things compiled: loops over a range, whole and floating numbers, branches."""


def total(n):
    s = 0
    for i in range(n):
        if i % 3 == 0:
            s += i * 2
        else:
            s -= i
    return s


def floats(n):
    x = 0.5
    y = 0.0
    for i in range(n):
        y += x * i
        if y > 1e6:
            y -= 1e6
    return y


def grows(n):
    a = 1
    for _ in range(n):
        a = a * 3 + 1
    return a


def nested(n):
    c = 0
    i = 0
    while i < n:
        j = 0
        while j < 50:
            c += i ^ j
            j += 1
        i += 1
    return c


def changes(n):
    s = 0
    for i in range(n):
        s += i
        if i == n - 5:
            s = float(s)
    return s


if __name__ == "__main__":
    for _ in range(3):
        print(total(100000), floats(100000), grows(300), nested(3000), changes(60000))
