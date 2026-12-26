"""Independent capacitated feasibility tests. No learner inputs beyond the requested edges."""


def can_hide(values, allowed):
    # Integer-valued transportation by alternating path augmentation on row and column nodes.
    n = len(values)
    remaining = list(values)
    used = [[0] * n for _ in values]
    donors = [set() for _ in values]
    for start, left in enumerate(values):
        while left:
            prev = [-1] * n
            reach = [-1] * n
            prev[start] = n
            queue = [start]
            final = -1
            for i in queue:
                for j in allowed[i]:
                    if reach[j] >= 0:
                        continue
                    reach[j] = i
                    if remaining[j]:
                        final = j
                        break
                    for k in donors[j]:
                        if prev[k] < 0:
                            prev[k] = j
                            queue.append(k)
                if final >= 0:
                    break
            if final < 0:
                return False
            val = min(left, remaining[final])
            i = reach[final]
            while i != start:
                val = min(val, used[i][prev[i]])
                i = reach[prev[i]]
            left -= val
            remaining[final] -= val
            j = final
            while True:
                i = reach[j]
                used[i][j] += val
                donors[j].add(i)
                if i == start:
                    break
                j = prev[i]
                used[i][j] -= val
                if used[i][j] == 0:
                    donors[j].remove(i)
    return True


def distinguish(values, roles):
    allowed = [
        [j for j, b in enumerate(roles) if i != j and a + b not in {"CC", "CP", "PC"}]
        for i, a in enumerate(roles)
    ]
    return not can_hide(values, allowed)
