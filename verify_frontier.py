"""Verify the exact state/read trade-off for seven binary cards (Python 3.10+)."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb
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
    if code == 0:
        if read(2) == 0:
            return 5
        return 3 if read(3) else 4
    if read(3) == 0:
        return 5
    return 4 if read(4) else 5


def check_constructions(rows):
    group_a = {"00111", "10011", "10101", "1101", "111"}
    worst = [0, 0, 0]
    recovery_counts = [Counter() for _ in worst]
    for case in rows:
        prefix = "".join(map(str, case.prefix))
        code = 0 if prefix in group_a else 1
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


def main():
    if not __debug__:
        raise SystemExit("Run without -O or -OO so that the verification checks execute.")
    rows = tuple(cases())
    prefixes = sorted({case.prefix for case in rows})
    assert len(rows) == 64 and len(prefixes) == 10
    worst, recovery_counts = check_constructions(rows)
    assert worst == [4, 2, 0]
    assert recovery_counts == [{3: 16, 4: 48}, {1: 20, 2: 44}, {0: 64}]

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
    assert mean_reads == [Fraction(87, 16), Fraction(27, 8), Fraction(27, 16)]
    reference_mean = Fraction(baseline_total, len(rows))
    assert [m / reference_mean for m in mean_reads] == [Fraction(29, 9), 2, 1]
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

    print(f"{len(rows)} inputs, {len(prefixes)} early-stop prefixes")
    print("Zero bits and slack 3: no feasible tree")
    print(f"One bit and slack 1: {len(feasible_groups)} feasible groups,"
          f" {valid_splits} of 512 feasible splits")
    print("Minimum slack for 0, 1, and 2 bits: 4, 2, 0")
    print("Minimal conflicts: 48 triples and 1 quadruple")
    print("Splits satisfying all triples: 1. Splits satisfying all edges: 0.")
    print("Seven-prefix proof: all 10 conflicts verified, no two-coloring")
    print("Mean reads for the three constructions: " + ", ".join(map(str, mean_reads)))


if __name__ == "__main__":
    main()
