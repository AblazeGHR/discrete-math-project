"""Check the seven-card optima and test general constructions (Python 3.10+)."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb, inf
from typing import NamedTuple


class Case(NamedTuple):
    bits: tuple[int, ...]
    prefix: tuple[int, ...]
    baseline: int
    accepted: bool


def cases():
    for bits in product((0, 1), repeat=7):
        if sum(bits[:5]) < 3:
            continue
        cursor = [i for i, bit in enumerate(bits, 1) if bit][2]
        suffix = bits[cursor:]
        baseline = suffix.index(1) + 1 if 1 in suffix else len(suffix)
        yield Case(bits, bits[:cursor], baseline, sum(bits) >= 4)


def verify_after_stop(read, cursor):
    return any(read(address) for address in range(cursor + 1, 8))


def cursor_without_code(read):
    count = 0
    for address in range(1, 5):
        count += read(address)
        if count == 3:
            return address
    return 5


def cursor_with_one_bit(read, code):
    if code:
        return 3 if read(1) and read(2) else 5
    return 4 if read(4) else 5


def check_constructions(rows):
    worst = [0, 0, 0]
    recovery_counts = [Counter() for _ in worst]
    for case in rows:
        code = sum(case.prefix[:3]) % 2
        true_cursor = len(case.prefix)
        for width in range(3):
            reads = []

            def read(address):
                reads.append(address)
                return case.bits[address - 1]

            if width == 0:
                cursor = cursor_without_code(read)
            elif width == 1:
                cursor = cursor_with_one_bit(read, code)
            else:
                cursor = true_cursor  # Decode the stored value true_cursor - 3.
            assert cursor == true_cursor
            assert verify_after_stop(read, cursor) == case.accepted
            extra_reads = len(reads) - case.baseline
            worst[width] = max(worst[width], extra_reads)
            recovery_counts[width][extra_reads] += 1
    return worst, recovery_counts


def feasibility_test(slack):
    @cache
    def feasible(compatible, unread):
        if not compatible:
            return True
        spent = 7 - len(unread)
        deadline = min(case.baseline + slack for case in compatible)
        if spent > deadline:
            return False
        if len({case.accepted for case in compatible}) == 1:
            return True
        if spent == deadline:
            return False

        for address in unread:
            remaining = tuple(i for i in unread if i != address)
            branches = tuple(
                tuple(case for case in compatible if case.bits[address] == bit)
                for bit in (0, 1)
            )
            if all(feasible(branch, remaining) for branch in branches):
                return True
        return False

    return feasible


def check_coloring(prefixes, feasible_groups):
    """Recover minimal conflicts and verify the ten groups in the hand proof."""
    names = ["".join(map(str, p)) for p in prefixes]
    feasible = {
        frozenset(p for i, p in enumerate(names) if mask & (1 << i))
        for mask in feasible_groups
    }
    vertices = frozenset(names)
    edges = set()
    for size in range(1, len(names) + 1):
        for group in combinations(names, size):
            edge = frozenset(group)
            if edge not in feasible and all(edge - {v} in feasible for v in edge):
                edges.add(edge)
    assert Counter(map(len, edges)) == {3: 48, 4: 1}

    a = "111"
    b = ["0111", "1011", "1101"]
    c = {(0, 1): "00111", (0, 2): "01011", (1, 2): "10011"}
    four = frozenset([a, *c.values()])
    proof = {four}
    for (i, j), cij in c.items():
        k = 3 - i - j  # The remaining index among 0, 1, 2.
        proof.add(frozenset([a, b[i], b[j]]))
        proof.add(frozenset([a, b[k], cij]))
        proof.add(frozenset([b[i], b[j], cij]))
    assert len(proof) == 10 and proof <= edges

    def splits(points, constraints):
        # Fix A on the red side to remove the red/blue symmetry.
        others = sorted(points - {a})
        for colors in product((False, True), repeat=len(others)):
            red = {a} | {v for v, chosen in zip(others, colors) if chosen}
            if all(red & edge and edge - red for edge in constraints):
                yield red

    seven = frozenset().union(*proof)
    assert len(seven) == 7 and not list(splits(seven, proof))
    assert list(splits(vertices, edges - {four})) == [four]
    assert not list(splits(vertices, edges))


def check_optimal_means(rows, prefixes):
    """Minimize total reads via bit sets, independently of the PDF tuple recursion."""
    def subset(predicate):
        return sum(1 << i for i, row in enumerate(rows) if predicate(row))

    yes = subset(lambda row: row.accepted)
    columns = [subset(lambda row: row.bits[i]) for i in range(7)]
    masks = [subset(lambda row: row.prefix == p) for p in prefixes]
    groups = [sum(v for i, v in enumerate(masks) if m & (1 << i))
              for m in range(1 << len(prefixes))]
    full = len(groups) - 1

    stops = [subset(lambda r: len(r.prefix) == d) for d in (3, 4, 5)]

    def optimizer(slack, joint=False):
        due = [subset(lambda r: r.baseline + slack <= q) for q in range(8)]

        @cache
        def total(v, q=0):
            # A child is only reached if every parent row can pay for one read.
            if (not (v & yes) or not (v & ~yes)) and (
                    not joint or any(not (v & ~g) for g in stops)):
                return 0
            if v & due[q]:
                return inf
            best = inf
            for col in columns:
                a = v & col
                b = v ^ a
                if a and b:  # A previously queried card can never split v.
                    best = min(best, total(a, q + 1) + total(b, q + 1))
            return v.bit_count() + best
        return total

    assert optimizer(4)(groups[full]) == 308
    cost = optimizer(2)
    totals = {m: cost(groups[m]) + cost(groups[m ^ full])
              for m in range(1, full + 1, 2)}
    assert Counter(totals.values()) == {
        174: 4, 178: 3, 200: 21, 204: 6, 224: 12, 228: 18, inf: 448}
    odd = sum(1 << i for i, p in enumerate(prefixes) if sum(p[:3]) % 2)
    assert (cost(groups[odd]), cost(groups[odd ^ full])) == (96, 78)
    winners = {m for m, v in totals.items() if v == min(totals.values())}
    # The other three optimal partitions each move one five-card prefix.
    extras = [i for i, p in enumerate(prefixes) if len(p) == 5 and p[3] == 0]
    assert winners == {odd} | {odd | (1 << i) for i in extras}
    early = {m for m in winners
             if len({(p[:3], (m >> i) & 1) for i, p in enumerate(prefixes)}) == 7}
    assert early == {odd}
    # Asking for (answer, stop) relaxes recovery followed by the reference scan.
    assert optimizer(4, joint=True)(groups[full]) == 332
    joint = optimizer(2, joint=True)
    lower = {m: joint(groups[m]) + joint(groups[m ^ full]) for m in totals}
    assert min(lower.values()) == 188
    joint_best = {m for m, v in lower.items() if v == 188}
    assert len(joint_best) == 6 and joint_best & winners == winners - {odd}
    check_recovery(rows, groups, joint_best, odd)
    by_stop = {m for m in totals
               if len({(len(p), (m >> i) & 1) for i, p in enumerate(prefixes)}) == 3}
    assert len(by_stop) == 4 and all(totals[m] == inf for m in by_stop)

    counts = Counter()
    for row in rows:
        addresses = []

        def read(i):
            addresses.append(i)
            return row.bits[i - 1]

        bit = sum(row.prefix[:3]) % 2
        if bit:
            d = 3 if read(1) and read(2) else 5
            answer = verify_after_stop(read, d)
        else:
            answer = read(6) or (read(4) and read(5)) or read(7)
        assert answer == row.accepted
        assert len(addresses) <= row.baseline + 2
        counts[bit] += len(addresses)
    assert counts == {0: 78, 1: 96}
    assert Fraction(sum(counts.values()), len(rows)) == Fraction(87, 32)


def check_recovery(rows, groups, joint_best, odd):
    """Recover d with full random access, then pay for uncached reference reads."""
    full = len(groups) - 1
    for slack in (2, 4):
        @cache
        def recover(v, used):
            if not v:
                return 0
            spent = used.bit_count()
            compatible = [i for i in range(len(rows)) if v >> i & 1]
            limit = min(rows[i].baseline for i in compatible) + slack
            if spent > limit:
                return inf
            stops = {len(rows[i].prefix) for i in compatible}
            if len(stops) == 1:
                d = stops.pop()
                total = 0
                for i in compatible:
                    b = rows[i].baseline
                    new = b - ((used >> d) & ((1 << b) - 1)).bit_count()
                    if spent + new > b + slack:
                        return inf
                    total += new
                return total
            if spent == limit:
                return inf
            best = inf
            for q in range(7):
                a = sum(1 << i for i in compatible if rows[i].bits[q])
                if a and a != v:
                    seen = used | (1 << q)
                    best = min(best, recover(a, seen) + recover(v ^ a, seen))
            return len(compatible) + best

        if slack == 4:
            assert recover(groups[full], 0) == 332
        else:
            totals = {m: recover(groups[m], 0) + recover(groups[full ^ m], 0)
                      for m in range(1, full+1, 2)}
            assert min(totals.values()) == 188 and totals[odd] == 192
            assert {m for m, v in totals.items() if v == 188} == joint_best
        recover.cache_clear()

    # Replay both policies on exactly the same stored partition.
    counts = Counter()
    for row in rows:
        p = row.prefix
        first = bool(sum(p[:3]) % 2 or p == (0, 1, 1, 0, 1))
        for mode in ('direct', 'recover', 'zero'):
            seen = set()

            def read(q):
                seen.add(q)
                return row.bits[q-1]

            if mode == 'direct' and not first:
                # Moving 01101 changes the frequencies. Testing 4 before 5
                # still gives the right answers but costs 70 instead of 68.
                answer = read(6) or (read(5) and read(4)) or read(7)
            else:
                if mode == 'zero':
                    ones = 0
                    for i in range(1, 5):
                        ones += read(i)
                        if ones == 3 or i-ones == 2:
                            break
                    d = i if ones == 3 else 5
                elif first:
                    d = 3 if read(1) and read(2) else 5
                else:
                    d = 4 if not read(5) or read(4) else 5
                assert d == len(p)
                answer = verify_after_stop(read, d)
            assert answer == row.accepted
            assert len(seen) <= row.baseline + (4 if mode == 'zero' else 2)
            counts[mode, first] += len(seen)
    assert [counts['direct', b] for b in (True, False)] == [106, 68]
    assert [counts['recover', b] for b in (True, False)] == [106, 82]
    assert counts['zero', True] + counts['zero', False] == 332


def local_bit(x, k):
    # x stops exactly at the kth 1 in a block of at most five cards.
    d = len(x)
    if k == 1:
        return int(d > 3)
    if k == 2:
        return int(d > 3 and sum(x[:3]) == 1)
    if k == 3:
        return sum(x[:3]) % 2
    if k == 4:
        return d - 4
    return 0


def local_stop(read, k, bit):
    if k == 1:
        if bit:
            return 4 if read(4) else 5
        return 1 if read(1) else (2 if read(2) else 3)
    if k == 2:
        if bit:
            return 4 if read(4) else 5
        return (5, 3, 2)[read(1) + read(2)]
    if k == 3:
        if bit:
            return 3 if read(1) and read(2) else 5
        return 4 if read(4) else 5
    return 4 + bit if k == 4 else 5


def encode(p, t, m):
    end = 2*t + 1 - m
    cut = end - 5
    if len(p) > end:
        return len(p) - end + 1
    if len(p) <= cut:
        return 0
    return local_bit(p[cut:], t - sum(p[:cut]))


def decode(read, t, m, msg):
    end = 2*t + 1 - m
    if msg > 1:
        return end + msg - 1
    cut = end - 5
    k = t
    for i in range(1, cut+1):
        k -= read(i)
        if not k:
            return i
    assert 1 <= k <= 5
    return cut + local_stop(lambda j: read(cut+j), k, msg)


def check_prefixes(limit=9):
    checked = 0
    for t in range(3, limit+1):
        for x in product((0,1), repeat=2*t-1):
            if sum(x) < t:
                continue
            d = [i for i,b in enumerate(x,1) if b][t-1]
            for m in range(2,t):
                probes = []
                def read(i):
                    assert 1 <= i <= len(x)
                    probes.append(i)
                    return x[i-1]
                msg = encode(x[:d], t, m)
                assert 0 <= msg < m
                assert decode(read, t, m, msg) == d
                assert len(probes) <= 2*t-m-2
                checked += 1
    return checked


def check_hitting_sets():
    """Compare brute-force transversals with unrestricted decision trees."""
    count = minimal = 0
    for t in range(2, 5):
        for n in (2*t, 2*t+1):
            for h in range(t+1, n-t+2):
                for j in range(1, t):
                    edges = list(combinations(range(t), j))
                    prefixes = [(1,)*t] + [
                        tuple(int(q not in z) for q in range(t)) + (1,)*j
                        for z in edges]
                    data, blocks = [], []
                    for p in prefixes:
                        start = len(data)
                        for tail in product((0, 1), repeat=n-len(p)):
                            b = next(k for k in range(1, len(tail)+1)
                                     if sum(tail[:k]) >= h-t or
                                     sum(tail[:k])+len(tail)-k < h-t)
                            data.append(Case(p+tail, p, b, sum(p+tail) >= h))
                        blocks.append(low(len(data)) ^ low(start))
                    columns = [sum(1 << i for i, row in enumerate(data) if row.bits[q])
                               for q in range(n)]
                    yes = sum(1 << i for i, row in enumerate(data) if row.accepted)
                    due = {k: sum(1 << i for i, row in enumerate(data) if row.baseline <= k)
                           for k in range(-t, n+1)}

                    @cache
                    def feasible(v, offset):
                        if not v & yes or not v & ~yes:
                            return True
                        if v & due[offset]:
                            return False
                        return any(feasible(a, offset+1) and feasible(v ^ a, offset+1)
                                   for col in columns if (a := v & col) and a != v)

                    for mask in range(1, 1 << len(edges)):
                        family = [set(z) for i, z in enumerate(edges) if mask >> i & 1]
                        tau = next(k for k in range(1, t+1)
                                   if any(all(z.intersection(s) for z in family)
                                          for s in combinations(range(t), k)))
                        v = blocks[0] | sum(m for i, m in enumerate(blocks[1:])
                                            if mask >> i & 1)
                        assert feasible(v, -tau) and not feasible(v, 1-tau)
                        count += 1
                    # U has j+1 elements. Remove every prefix in turn.
                    conflict = [blocks[0]] + [blocks[i+1] for i, z in enumerate(edges)
                                               if max(z) <= j]
                    assert len(conflict) == j+2 and not feasible(sum(conflict), -1)
                    assert all(feasible(sum(conflict) ^ block, -1) for block in conflict)
                    minimal += 1
                    feasible.cache_clear()
    assert (count, minimal) == (330, 18)
    return count, minimal


def check_two_reads():
    """Enumerate each legal normalized prefix once, using one-based positions."""
    count = 0
    for t in range(2, 13):
        last = 2*t - 1
        tests = {t: (1, t)}
        tests.update({j: (j,) for j in range(t+1, last)})
        assert len(tests) == t-1
        before = count
        for d in range(t, last+1):
            for zeros in combinations(range(1, d), d-t):
                # The encoder sees only the zeros before the stopping 1.
                msg = d
                if d == last:
                    msg = next(j for j, test in tests.items()
                               if any(i in zeros for i in test))
                # The verifier knows just the message and the tested bits.
                test = tests[msg]
                assert len(test) <= 2 and max(test) <= d
                decoded = msg if all(i not in zeros for i in test) else last
                assert decoded == d
                count += 1
        assert count - before == comb(last, t)
    return count


def layer_pairs(t):
    """Card 1 is bit 0. Each mask marks the zeros in the first t cards."""
    masks = sorted(range((1 << t) - 1), key=int.bit_count)
    for x, y in combinations(masks, 2):
        d, e = t + x.bit_count(), t + y.bit_count()
        if d < e:
            yield x, y, d, e


def low(k):
    return (1 << k) - 1


def check_layer_witnesses():
    """Verify the three rows V, N, Y for adjacent and widely separated stops."""
    count = 0
    for t in range(2, 9):
        for x, y, d, e in layer_pairs(t):
            for r, padding in product((1, 2, t, 2*t+1), (0, 3)):
                n, h, z = 2*t+r-1+padding, t+r, e+r
                late = low(z) ^ y
                no = late ^ (1 << (z-1))
                early = low(z-1) ^ x
                assert z <= n and 0 < (no ^ early) == (x ^ y) < (1 << t)
                assert late.bit_count() == h and no.bit_count() == h-1
                assert early.bit_count() >= h
                for row, stop in ((late, e), (no, e), (early, d)):
                    assert (row & low(stop)).bit_count() == t
                    assert row >> (stop-1) & 1 and stop-t < t
                    if row != no:
                        assert (row >> stop) & low(r) == low(r)
                count += 1
    return count


def check_layer_trees():
    """Search all suffix completions independently of the three-row proof."""
    cases = pairs = choices = 0
    for t in range(2, 6):
        for n in range(2*t, min(11, 2*t+2)+1):
            for r in range(1, n-2*t+2):
                cases += 1
                for x, y, d, e in layer_pairs(t):
                    pairs += 1
                    data = []
                    for mask, stop in ((x, d), (y, e)):
                        for tail in range(1 << (n-stop)):
                            row = (low(stop) ^ mask) | (tail << stop)
                            for length in range(1, n-stop+1):
                                ones = (tail & low(length)).bit_count()
                                if ones >= r or ones + n-stop-length < r:
                                    break
                            data.append((row, tail.bit_count() >= r, length+1))
                    # Each bit of a column stands for one possible input row.
                    yes = sum(1 << i for i, (_, ok, _) in enumerate(data) if ok)
                    columns = [sum(1 << i for i, (a, _, _) in enumerate(data)
                                   if a >> q & 1) for q in range(n)]
                    due = [sum(1 << i for i, (_, _, b) in enumerate(data)
                               if b <= k) for k in range(n+1)]

                    @cache
                    def feasible(rows, spent):
                        if not rows & yes or not rows & ~yes:
                            return True
                        if rows & due[spent]:
                            return False
                        return any(feasible(a, spent+1) and feasible(rows ^ a, spent+1)
                                   for col in columns if (a := rows & col) and a != rows)

                    # Allow any subset of shared mandatory cards to return 1.
                    # Try every next query outside that overlap, then let the
                    # tree choose freely on both branches.
                    overlap = (low(r) << d) & (low(r) << e)
                    seen = overlap
                    while True:
                        rows = low(len(data))
                        for q, col in enumerate(columns):
                            if seen >> q & 1:
                                rows &= col
                        spent = seen.bit_count() + 1
                        for q, col in enumerate(columns):
                            if overlap >> q & 1:
                                continue
                            ok = feasible(rows & col, spent) and feasible(rows & ~col, spent)
                            choices += 1
                            distinguishes = bool((x ^ y) >> q & 1)
                            assert not ok or distinguishes
                            if not seen:
                                assert ok == distinguishes
                        if not seen:
                            break
                        seen = (seen-1) & overlap
                    feasible.cache_clear()
    return cases, pairs, choices


def check_adversary():
    # Ordinary positions are exchangeable. Try every rank for the special
    # position u, including last. The two blocks use independent counters.
    count = 0
    for t in range(2, 20):
        for u in range(t, 2*t-1):
            for rank in range(1,u+1):
                order = list(range(1,u))
                order.insert(rank-1, u)
                ans = {}
                for i in order:
                    if i == u:
                        ans[i] = int(len(ans) < u-1)
                    else:
                        ordinary = len(ans) - (u in ans)
                        ans[i] = int(ordinary < t-2 or
                                     (ordinary == u-2 and u not in ans))
                assert sum(ans.values()) == t-1 and not ans[order[-1]]
                ans[order[-1]] = 1
                assert ans[u] and sum(ans.values()) == t
                count += 1
    return count


def check_small_instances():
    """Check the two-stop lemma by searching all feasible trees on small instances."""
    def test(t, h, n):
        data = []
        for x in product((0, 1), repeat=n):
            if sum(x[:2*t-1]) < t:
                continue
            d = [i for i, bit in enumerate(x, 1) if bit][t-1]
            end = next(q for q in range(d+1, n+1)
                       if sum(x[:q]) >= h or q - sum(x[:q]) > n-h)
            data.append((x, d, end - d, sum(x) >= h))

        def subset(test):
            return sum(1 << i for i, r in enumerate(data) if test(r))

        columns = [subset(lambda r: r[0][i]) for i in range(n)]
        yes = subset(lambda r: r[3])
        groups = {d: subset(lambda r: r[1] == d) for d in range(t, 2*t)}
        due = {q: subset(lambda r: r[2] <= q) for q in range(-2*t, n+1)}

        @cache
        def feasible(v, offset):
            # offset = reads already spent minus the allowed slack.
            if not (v & yes) or not (v & ~yes):
                return True
            if v & due[offset]:
                return False
            return any(feasible(a, offset+1) and feasible(v ^ a, offset+1)
                       for col in columns if (a := v & col) and a != v)

        for u, v in combinations(groups, 2):
            pair = groups[u] | groups[v]
            assert not feasible(pair, 1-u) and feasible(pair, -u)
        all_rows = sum(groups.values())
        assert not feasible(all_rows, 3-2*t) and feasible(all_rows, 2-2*t)
        feasible.cache_clear()

    for t in range(2, 5):
        for h in (t+1, t+2):
            for n in (h+t-1, h+t):
                test(t, h, n)


def check_witnesses(t, h, n):
    """Supplement. Check that the four conflict types persist for larger thresholds."""
    r = h - t
    a = "1" * t

    def prefix(x):
        assert len(x) == n and x.count("1") >= t
        d = [j for j, bit in enumerate(x, 1) if bit == "1"][t - 1]
        assert x[:d].count("0") < t
        return x[:d]

    def tight(p):
        x = (p + "1" * r).ljust(n, "0")
        assert prefix(x) == p and x.count("1") == h
        return x

    def opposite(x, addresses, p):
        assert all(x[i] == "1" for i in addresses)
        y = "".join("0" if i in addresses else bit for i, bit in enumerate(x))
        assert prefix(y) == p and y.count("1") < h
        return y

    b = [a[:i] + "0" + a[i + 1:] + "1" for i in range(3)]
    for p in [a, *b]:
        x = tight(p)
        for j in range(len(p), len(p) + r):
            opposite(x, {j}, p)

    wide = ("1" * max(h, t + 2)).ljust(n, "0")
    assert prefix(wide) == a and wide[t:h] == "1" * r
    if r == 1:
        opposite(wide, {t, t + 1}, a)
    else:
        assert wide == tight(a)

    for i in range(3):
        j, k = [q for q in range(3) if q != i]
        c = "".join("1" if q == i else "0" for q in range(3)) + "1" * (t - 1)
        # Group 1 forces each extra card i. Group 2 matches all forced replies.
        opposite(tight(a), {i}, b[i])
        no = opposite(wide, {j, k}, c)
        assert no[i] == "1" and no[t:h] == "1" * r
        # Group 3 has identical suffix intervals but different forced extras.
        opposite(tight(b[j]), {k}, c)
        opposite(tight(b[k]), {j}, c)
        # Group 4 must hit every pair among the first three positions.
        assert {q for q in range(n) if wide[q] != no[q]} == {j, k}


def check_raw_distribution():
    """Measure the stated verifier on original rows, including both winners."""
    counts = Counter()
    for x in product((0, 1), repeat=7):
        votes = [0, 0]
        for d, card in enumerate(x, 1):
            votes[card] += 1
            if votes[card] == 3:
                winner = card
                break
        bit = x[:3].count(winner) % 2
        for baseline, card in enumerate(x[d:], 1):
            if card == winner:
                break
        probes = []

        def read(i):
            probes.append(i)
            return x[i - 1] == winner

        if bit:
            stop = 3 if read(1) and read(2) else 5
            assert stop == d
            answer = verify_after_stop(read, stop)
        else:
            answer = read(6) or (read(4) and read(5)) or read(7)
        assert answer == (x.count(winner) >= 4)
        counts[winner, bit, len(probes) - baseline] += 1
    expected = {(0, -1): 6, (0, 0): 12, (0, 1): 12, (0, 2): 6,
                (1, 1): 8, (1, 2): 20}
    assert counts == {(a, b, delta): v for a in (0, 1)
                      for (b, delta), v in expected.items()}
    return [sum(v for (_, _, d), v in counts.items() if d == delta)
            for delta in (-1, 0, 1, 2)]


def main():
    if not __debug__:
        raise SystemExit("Run without -O or -OO so that the verification checks execute.")
    rows = tuple(cases())
    prefixes = sorted({case.prefix for case in rows})
    assert len(rows) == 64 and len(prefixes) == 10
    worst, recovery_counts = check_constructions(rows)
    assert worst == [4, 2, 0]
    assert recovery_counts == [{3: 16, 4: 48}, {1: 44, 2: 20}, {0: 64}]

    totals_by_stop = Counter(len(case.prefix) for case in rows)
    assert totals_by_stop == {d: comb(d - 1, 2) * 2 ** (7 - d) for d in (3, 4, 5)}
    baseline_means = [
        Fraction(sum(case.baseline for case in rows if len(case.prefix) == d), count)
        for d, count in sorted(totals_by_stop.items())
    ]
    assert baseline_means == [Fraction(15, 8), Fraction(7, 4), Fraction(3, 2)]
    baseline_total = sum(case.baseline for case in rows)
    mean_reads = [
        Fraction(baseline_total + sum(reads * count for reads, count in counts.items()),
                 len(rows))
        for counts in recovery_counts
    ]
    assert Fraction(3) - Fraction(87, 32) == Fraction(18, 64)
    assert mean_reads == [Fraction(87, 16), Fraction(3), Fraction(27, 16)]
    reference_mean = Fraction(baseline_total, len(rows))
    assert [m / reference_mean for m in mean_reads] == [Fraction(29, 9), Fraction(16, 9), 1]
    unread = tuple(range(7))

    at_three = feasibility_test(3)
    assert not at_three(rows, unread)
    first_branches = []
    for address in unread:
        remaining = tuple(i for i in unread if i != address)
        first_branches.append(tuple(
            at_three(tuple(case for case in rows if case.bits[address] == bit),
                     remaining)
            for bit in (0, 1)
        ))
    assert first_branches == [(False, False)] * 5 + [(False, True)] * 2

    prefix_index = {prefix: i for i, prefix in enumerate(prefixes)}
    at_one = feasibility_test(1)
    full = (1 << len(prefixes)) - 1
    feasible_groups = set()
    for mask in range(full + 1):
        compatible = tuple(
            case for case in rows if mask & (1 << prefix_index[case.prefix])
        )
        if at_one(compatible, unread):
            feasible_groups.add(mask)
    size_counts = Counter(mask.bit_count() for mask in feasible_groups)
    assert [size_counts[k] for k in range(11)] == [1, 10, 45, 72, 51, 15, 2, 0, 0, 0, 0]
    valid_splits = sum(
        mask in feasible_groups and (full ^ mask) in feasible_groups
        for mask in range(0, full + 1, 2)
    )
    assert valid_splits == 0
    check_coloring(prefixes, feasible_groups)
    triple_prefixes = {(0, 0, 1, 1, 1), (0, 1, 0, 1, 1), (0, 1, 1, 1)}
    triple_rows = tuple(case for case in rows if case.prefix in triple_prefixes)
    assert not at_one(triple_rows, unread)
    infeasible_replies = (0, 1, 1, 1, 1, 0, 0)
    for address, bit in zip(unread, infeasible_replies):
        child = tuple(case for case in triple_rows if case.bits[address] == bit)
        remaining = tuple(i for i in unread if i != address)
        assert not at_one(child, remaining)

    check_optimal_means(rows, prefixes)
    families, conflicts = check_hitting_sets()
    check_small_instances()
    raw_counts = check_raw_distribution()
    witness_cases = 0
    for t, r, extra in product(range(3, 31), range(1, 25), (0, 1, 4)):
        check_witnesses(t, t + r, 2 * t + r - 1 + extra)
        witness_cases += 1
    orders = check_adversary()
    trials = check_prefixes()
    recovery = check_two_reads()
    triples = check_layer_witnesses()
    instances, pairs, choices = check_layer_trees()
    assert (recovery, triples) == (1830269, 275200)
    assert (instances, pairs, choices) == (21, 1635, 20773)
    print(f"{len(rows)} inputs, {len(prefixes)} early-stop prefixes")
    print("Zero bits and slack 3: no feasible tree")
    print(f"One bit and slack 1: {len(feasible_groups)} feasible groups,"
          f" {valid_splits} of 512 feasible splits")
    print("Minimum slack for 0, 1, and 2 bits: 4, 2, 0")
    print("Minimal conflicts: 48 triples and 1 quadruple")
    print("Splits satisfying all triples: 1. Splits satisfying all edges: 0.")
    print("Seven-prefix proof: all 10 conflicts verified, no two-coloring")
    print("Section 4 strategy means: " + ", ".join(map(str, mean_reads)))
    print("Optimal means at slack 4 (zero bits), 2 (one bit): 77/16, 87/32")
    print("Recovery means at the same slacks: 83/16, 47/16. Six best splits, three shared.")
    print(f"Hitting sets: {families} families, {conflicts} minimality checks with deletions.")
    print("Four optimal splits per winner, 16 pairs up to separate message swaps.")
    print("Only parity uses the first three normalized cards alone among optimal splits.")
    print("Original rows with extra reads -1, 0, 1, 2:", raw_counts)
    print(f"Generalized conflicts checked on {witness_cases} parameter triples.")
    print("Two-stop and zero-bit bounds verified on 12 small parameter sets.")
    print(f"Checked {orders} query ranks and {trials} normalized prefix/budget cases.")
    print(f"Two-read recovery: {recovery} distinct normalized prefixes.")
    print(f"Layer argument: {triples} triples of rows V, N, Y.")
    print(f"Slack 1 search: {instances} instances, {pairs} cross-layer pairs,"
          f" {choices} forced query choices.")


if __name__ == "__main__":
    main()
