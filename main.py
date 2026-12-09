import os
from bisect import bisect_right


def cap_dp(items, cap):
    items.sort()
    dp = [0] * (cap + 1)
    hi = 0
    if cap <= 150:
        for w, v in items:
            hi = min(cap, hi + w)
            for c in range(hi, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
        return max(dp)
    for w, v in items:
        prev = hi
        hi = min(cap, hi + w)
        if hi > prev:
            dp[prev + 1:hi + 1] = [dp[prev]] * (hi - prev)
        dp[w:hi + 1] = [a if a >= b + v else b + v
                        for a, b in zip(dp[w:hi + 1], dp)]
    return dp[hi]


def val_dp(items, total_v, cap):
    items.sort(key=lambda t: t[1])
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    hi = 0
    if total_v <= 150:
        for w, v in items:
            hi = min(total_v, hi + v)
            for x in range(hi, v - 1, -1):
                nw = dp[x - v] + w
                if nw < dp[x]:
                    dp[x] = nw
    else:
        for w, v in items:
            hi = min(total_v, hi + v)
            dp[v:hi + 1] = [a if a <= b + w else b + w
                            for a, b in zip(dp[v:hi + 1], dp)]
    for x in range(total_v, -1, -1):
        if dp[x] <= cap:
            return x
    return 0


def meet_in_middle(items, cap):
    half = len(items) // 2

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(a + w, b + v) for a, b in out if a + w <= cap]
        return out

    left = subsets(items[:half])
    right = subsets(items[half:])
    right.sort()
    pw = []
    pv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            pw.append(w)
            pv.append(v)
    ans = 0
    for w, v in left:
        cand = v + pv[bisect_right(pw, cap - w) - 1]
        if cand > ans:
            ans = cand
    return ans


def frontier(items, cap, budget):
    """Pareto frontier of (weight, value); None if work budget exceeded."""
    fw = [0]
    fv = [0]
    work = 0
    n = len(items)
    for i, (w, v) in enumerate(items):
        lf = len(fw)
        work += lf
        if work > budget or (i & 7) == 7 and work + (n - i) * lf > budget:
            return None
        cw = []
        cv = []
        lim = cap - w
        for a, b in zip(fw, fv):
            if a > lim:
                break
            cw.append(a + w)
            cv.append(b + v)
        nw = []
        nv = []
        nw_add = nw.append
        nv_add = nv.append
        x = y = 0
        best = -1
        lc = len(cw)
        while x < lf or y < lc:
            if y >= lc or (x < lf and fw[x] < cw[y]):
                a, b = fw[x], fv[x]
                x += 1
            elif x >= lf or cw[y] < fw[x]:
                a, b = cw[y], cv[y]
                y += 1
            else:
                a = fw[x]
                b = fv[x] if fv[x] >= cv[y] else cv[y]
                x += 1
                y += 1
            if b > best:
                best = b
                nw_add(a)
                nv_add(b)
        fw, fv = nw, nv
    return fv[-1]


def group_by_weight(items, cap):
    groups = {}
    for w, v in items:
        groups.setdefault(w, []).append(v)
    out = []
    for w, vs in groups.items():
        k = cap // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        out += [(w, v) for v in vs]
    return out


def group_by_value(items, cap, total_v):
    groups = {}
    for w, v in items:
        groups.setdefault(v, []).append(w)
    out = []
    for v, ws in groups.items():
        ws.sort()
        k = total_v // v
        acc = 0
        for w in ws[:k]:
            acc += w
            if acc > cap:
                break
            out.append((w, v))
    return out


def solve_case(items, cap, total_w, total_v):
    if total_w <= cap:
        return total_v
    n = len(items)
    if cap <= 5000 and n > 1000 and n > 4 * cap:
        items = group_by_weight(items, cap)
        n = len(items)
        total_w = sum(w for w, v in items)
        total_v = sum(v for w, v in items)
        if total_w <= cap:
            return total_v
    elif total_v <= 5000 and n > 1000 and n > 4 * total_v:
        items = group_by_value(items, cap, total_v)
        n = len(items)
        total_w = sum(w for w, v in items)
        total_v = sum(v for w, v in items)
        if total_w <= cap:
            return total_v
    cap_cells = n * cap
    val_cells = n * total_v
    best_cells = cap_cells if cap_cells < val_cells else val_cells
    mitm_sub = 1 << ((n + 1) // 2) if n <= 34 else None
    if n <= 14 and best_cells >= 350:
        return meet_in_middle(items, cap)
    if best_cells > 800:
        budget = best_cells // 10
        if mitm_sub is not None and mitm_sub * 2 < budget:
            budget = mitm_sub * 2
        ans = frontier(items, cap, budget)
        if ans is not None:
            return ans
    if mitm_sub is not None and mitm_sub * 31 < best_cells:
        return meet_in_middle(items, cap)
    if cap_cells <= val_cells:
        return cap_dp(items, cap)
    return val_dp(items, total_v, cap)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    out = []
    pos = 1
    for _ in range(nums[0]):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        seg = nums[pos:pos + 2 * n]
        pos += 2 * n
        ws = seg[0::2]
        vs = seg[1::2]
        if not ws:
            out.append("0")
            continue
        if max(ws) <= cap and 0 not in vs:
            total_w = sum(ws)
            total_v = sum(vs)
            if total_w <= cap:
                out.append(str(total_v))
                continue
            items = list(zip(ws, vs))
        else:
            items = [(w, v) for w, v in zip(ws, vs) if w <= cap and v]
            total_w = sum(w for w, v in items)
            total_v = sum(v for w, v in items)
        out.append(str(solve_case(items, cap, total_w, total_v)))
    os.makedirs("/output", exist_ok=True)
    base = name[:-3] if name.endswith(".in") else name
    with open("/output/" + base + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
