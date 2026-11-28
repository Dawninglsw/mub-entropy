"""Independently check the Shannon variance formulas by direct Bloch-sphere integration.

Run: python verify_entropy.py
A custom list of Gauss-Legendre orders can follow the filename. No dependencies.
The azimuth rule uses four times as many points as the polar rule.
"""
import argparse
import math


def legendre_nodes(order):
    """Return (z, weight) for the normalized uniform measure on [-1, 1]."""
    for i in range(order):
        z = math.cos(math.pi * (i + 0.75) / (order + 0.5))
        for _ in range(25):
            prev, curr = 1.0, z
            for j in range(2, order + 1):
                prev, curr = curr, ((2 * j - 1) * z * curr - (j - 1) * prev) / j
            derivative = order * (z * curr - prev) / (z * z - 1.0)
            delta = curr / derivative
            z -= delta
            if abs(delta) < 4e-16:
                break
        else:
            raise ArithmeticError("Gauss-Legendre root did not converge")
        yield z, 1.0 / ((1.0 - z * z) * derivative**2)


def binary_entropy(projection):
    if not math.isfinite(projection) or abs(projection) > 1.0 + 2e-15:
        raise ArithmeticError(f"Invalid Bloch projection: {projection}")
    p = min(1.0, max(0.0, (1.0 + projection) / 2))
    if p == 0.0 or p == 1.0:
        return 0.0
    return -p * math.log(p) - (1.0 - p) * math.log1p(-p)


def sphere_variances(order):
    # For each fixed axis the first outcome probability is uniform on [0,1],
    # hence every tested entropy average has exact mean 1/2 in nats.
    nphi = 4 * order
    angles = [2 * math.pi * (j + 0.5) / nphi for j in range(nphi)]
    circle = [(math.cos(phi), math.sin(phi)) for phi in angles]
    totals = [0.0] * 4
    for z, weight in legendre_nodes(order):
        r = math.sqrt(1.0 - z * z)
        hz = binary_entropy(z)
        totals[2] += weight * (hz - 0.5)**2
        for cosine, sine in circle:
            x, y = r * cosine, r * sine
            hx = binary_entropy(x)
            h60 = binary_entropy(0.5 * z + math.sqrt(0.75) * x)
            averages = ((hz + hx) / 2, (hz + h60) / 2, (hx + binary_entropy(y) + hz) / 3)
            for idx, mean_entropy in zip((0, 1, 3), averages):
                totals[idx] += (weight / nphi) * (mean_entropy - 0.5)**2
    return totals


def overlap_series(x):
    # Used only at x=1/4, 1/2, 3/4. The uncomputed tail is at most
    # the first omitted coefficient times 1/(1-x).
    terms = []
    for k in range(2, 1000):
        value = x**k / (k * (k - 1))**2
        if value / (1 - x) < 1e-18:
            return math.fsum(terms)
        terms.append(value)
    raise ArithmeticError("overlap series did not converge")


def analytic_values():
    log2 = math.log(2.0)
    same = 7 / 12 - math.pi**2 / 18
    unbiased = 7 / 12 - 5 * math.pi**2 / 72 - log2**2 / 4 + log2 / 3
    rotated = unbiased + (overlap_series(.75) + overlap_series(.25) - 2 * overlap_series(.5)) / 6
    pauli = (4 * unbiased - same) / 3
    return (unbiased, rotated, same, pauli)


def absolute_errors(reference, observed, count):
    """Require exactly count finite comparisons, even on diagnostic grids."""
    if count < 1 or len(reference) != count or len(observed) != count:
        raise ValueError(f"Expected {count} results, got {len(reference)} and {len(observed)}")
    errors = [abs(a - b) for a, b in zip(reference, observed)]
    if not all(math.isfinite(error) for error in errors):
        raise ArithmeticError(f"Nonfinite comparison: {reference!r} vs {observed!r}")
    return errors


def check_tolerance(errors, tolerance):
    if not errors or not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("A nonempty error sequence and a finite nonnegative tolerance are required")
    if any(not math.isfinite(error) or not 0.0 <= error <= tolerance for error in errors):
        raise ArithmeticError(f"Errors {errors!r} exceed tolerance {tolerance:g} or are invalid")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("orders", nargs="*", type=int, default=[48, 192, 384],
                        help="polar quadrature orders (default: 48 192 384); orders below 192 are diagnostic only")
    orders = sorted(set(parser.parse_args().orders))
    if any(n < 2 for n in orders):
        parser.error("orders must be integers at least 2")
    reference = analytic_values()
    print("Cases: pair t=1/2, pair t=3/4, repeated basis, Pauli triple (nats squared)")
    print("Formula      ", "  ".join(f"{v:.12f}" for v in reference))
    for order in orders:
        values = sphere_variances(order)
        errors = absolute_errors(reference, values, 4)
        if order >= 192:
            check_tolerance(errors, 2e-9)
            status = "PASS (tolerance 2e-9)"
        else:
            status = "diagnostic only (accuracy gate starts at n=192)"
        print(f"Sphere n={order:<3} ", "  ".join(f"{v:.12f}" for v in values),
              f" max error {max(errors):.2g}  {status}")


if __name__ == "__main__":
    main()
