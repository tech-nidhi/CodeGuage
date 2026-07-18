"""
A deliberately problematic module used as a negative fixture.
Expected: low scores for complexity, nesting, naming, functions, edge cases.
"""


def p(d, t):
    result = 0
    for i in range(len(d)):
        if d[i] > 0:
            if t == "a":
                if d[i] > 10:
                    if d[i] > 100:
                        result += d[i] * 3
                    else:
                        result += d[i] * 2
                else:
                    result += d[i]
            elif t == "b":
                if d[i] > 50:
                    for j in range(d[i]):
                        if j % 2 == 0:
                            result += j
                        else:
                            result -= j
            else:
                result += d[i] * 0.5
        else:
            if t == "a":
                result -= 1
            elif t == "b":
                result -= 2
    return result


def q(d, t):
    result = 0
    for i in range(len(d)):
        if d[i] > 0:
            if t == "a":
                if d[i] > 10:
                    if d[i] > 100:
                        result += d[i] * 3
                    else:
                        result += d[i] * 2
                else:
                    result += d[i]
            elif t == "b":
                if d[i] > 50:
                    for j in range(d[i]):
                        if j % 2 == 0:
                            result += j
                        else:
                            result -= j
            else:
                result += d[i] * 0.5
        else:
            if t == "a":
                result -= 1
            elif t == "b":
                result -= 2
    return result


def process(a, b, c, d, e, f, g):
    try:
        x = a + b
        y = c - d
        z = e * f
        return x + y + z + g
    except:
        pass
