"""Compare induced mixed-qubit variances from solid-ball quadrature and overlap moments.

Run with Python 3, using only its standard library. The two bases have squared
overlap t=4/5 and are compared to the unbiased pair t=1/2. All three entropy
orders are checked independently on the 192 by 192 quadrature.
"""
import math

from verify_entropy import absolute_errors, binary_entropy, check_tolerance, legendre_nodes


ORDERS = (0.5, 1.0, 2.0)
PUBLISHED_GAPS = (0.0023826353996247, 0.0034888322233727, 9 / 3500)


def overlap_gap(q):
    # d=r=L=2. The two ordered basis pairs and the duplicated entries t,1-t
    # cancel the L² normalization, leaving the scalar expression below.
    t = 4 / 5
    if q == 1:
        scale = 1 / 20  # D(D+1) with D=4
    else:
        radial = math.gamma(4 + 2 * q) / math.gamma(4)
        scale = math.gamma(2 + q)**2 / (radial * (q - 1)**2)
    # k=2 coefficient of (-q)_k²/[k!(2)_k].
    power_coefficient = (q * (q - 1))**2 / 12
    terms = []
    for k in range(2, 1000):
        coefficient = (4 / ((k + 1) * k**2 * (k - 1)**2)
                       if q == 1 else power_coefficient)
        terms.append(scale * coefficient * (t**k + (1 - t)**k - 2 * 0.5**k))
        # For the three tested q, coefficients decrease from k=2 onwards.
        # Bound the uncomputed tail by a geometric series with ratio t.
        if 2 * scale * coefficient * t**(k + 1) / (1 - t) < 1e-18:
            return math.fsum(terms)
        power_coefficient *= (k - q)**2 / ((k + 1) * (k + 2))
    raise ArithmeticError("Overlap series did not converge")


def entropies(projection):
    shannon = binary_entropy(projection)
    p = min(1.0, max(0.0, (1 + projection) / 2))
    return (2 * (math.sqrt(p) + math.sqrt(1 - p) - 1), shannon, 2 * p * (1 - p))


def ball_gaps(order):
    # With z fixed, the (x,y) slice of the ball is a uniform disk. Its
    # rescaled x-coordinate has normalized weight 2 sqrt(1-u²)/π.
    semicircle = []
    for j in range(1, order + 1):
        angle = math.pi * j / (order + 1)
        semicircle.append((math.cos(angle), 2 * math.sin(angle)**2 / (order + 1)))
    # Calculate both means and raw second moments directly, without using the
    # analytic normalization or an analytic entropy mean.
    means = [[0.0] * 3 for _ in range(2)]
    seconds = [[0.0] * 3 for _ in range(2)]
    for z, uniform_weight in legendre_nodes(order):
        radius = math.sqrt(1 - z * z)
        z_weight = 1.5 * (1 - z * z) * uniform_weight
        first = entropies(z)
        for u, conditional_weight in semicircle:
            x = radius * u
            weight = z_weight * conditional_weight
            # The rotated axis is (4/5,0,3/5); its scalar product with z-hat
            # is 3/5 = 2t-1. The comparison axis is x-hat.
            for axes, projection in enumerate((x, (4 * x + 3 * z) / 5)):
                second = entropies(projection)
                for index in range(3):
                    average = (first[index] + second[index]) / 2
                    means[axes][index] += weight * average
                    seconds[axes][index] += weight * average**2
    baseline, rotated = [
        [m2 - m1**2 for m1, m2 in zip(mean, second_moment)]
        for mean, second_moment in zip(means, seconds)
    ]
    return tuple(a - b for a, b in zip(rotated, baseline))


def main():
    reference = tuple(overlap_gap(q) for q in ORDERS)
    check_tolerance(absolute_errors(PUBLISHED_GAPS, reference, len(ORDERS)), 1e-14)
    print("Induced solid-ball variance gaps at t=4/5 minus t=1/2")
    print("Entropy orders      q=1/2              q=1                q=2")
    print("Overlap series  ", "  ".join(f"{v:.15f}" for v in reference))
    for n in (96, 192):
        values = ball_gaps(n)
        errors = absolute_errors(reference, values, len(ORDERS))
        status = "diagnostic only"
        if n == 192:
            check_tolerance(errors, 1e-9)
            status = "PASS (per-case tolerance 1e-9)"
        print(f"Ball n={n:<3}     ", "  ".join(f"{v:.15f}" for v in values))
        print("Absolute errors ", "  ".join(f"{e:.3g}" for e in errors), status)


if __name__ == "__main__":
    main()
