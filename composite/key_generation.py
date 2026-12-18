"""Composite-only sampling for the 24 recommended GTLN parameter sets.

This module belongs to the experiment, not to the public-key attack.
The twelve-base primality decision is exact below PRIME_LIMIT.
"""
from dataclasses import dataclass
import hashlib
import json
from math import gcd, isqrt
import random
from cf_attack import Key

PRIME_LIMIT = 318665857834031151167461
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
SMALL_PRIMES = tuple(p for p in range(2, 300)
                     if all(p % q for q in range(2, isqrt(p)+1)))


def is_prime(x):
    """Exact below PRIME_LIMIT (Sorenson--Webster); never trial-divide to sqrt(x)."""
    if x >= PRIME_LIMIT:
        raise ValueError('Exact primality backend requires x < PRIME_LIMIT')
    if x < 2:
        return False
    for p in SMALL_PRIMES:
        if x % p == 0:
            return x == p
    d, s = x-1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        y = pow(a, d, x)
        if y == 1 or y == x-1:
            continue
        for _ in range(s-1):
            y = y*y % x
            if y == x-1:
                break
        else:
            return False
    return True


@dataclass(frozen=True)
class Params:
    n: int
    t: int
    b: int
    beta: int

    @property
    def z(self): return 1 << self.b

    @property
    def P(self): return 1 << (self.b+self.beta)

    @property
    def G(self):
        d = self.b+self.beta
        return 2*max(self.b+(self.t-1).bit_length()+(self.t-1)*d, self.t*d)+3


PARAMETERS = tuple(Params(*p) for p in [
    (85,22,60,1),(90,23,60,1),(90,26,50,15),(95,22,70,1),
    (95,25,55,1),(100,20,50,1),(100,25,55,1),(110,25,60,1),
    (110,30,40,20),(125,20,60,1),(125,25,40,1),(150,20,40,5),
    (150,30,30,20),(150,30,50,1),(175,30,45,1),(175,40,30,20),
    (200,40,70,1),(200,50,45,10),(225,45,45,5),(225,55,40,10),
    (250,60,50,1),(250,55,30,20),(300,60,50,1),(400,50,50,1)
])


STREAM_ID = 'gtln-composite-rejection-v1'


def make_rng(seed, set_id, trial):
    data = json.dumps([STREAM_ID, seed, set_id, trial], separators=(',', ':'))
    return random.Random(int.from_bytes(hashlib.sha256(data.encode()).digest(), 'big'))


def keygen(par, rng):
    """Sequential rejection followed by a random permutation.

    At each step the draw is uniform among the admissible integers for
    the current prefix. This does not imply uniformity on whole tuples.
    """
    if par not in PARAMETERS or par.P > PRIME_LIMIT:
        raise ValueError('Use one of the 24 paper parameter sets')
    ps = []
    prefix = 1
    draws = primes = shared = 0
    while len(ps) < par.n:
        p = rng.randrange(par.z, par.P)
        draws += 1
        if is_prime(p):
            primes += 1
            continue
        if gcd(p, prefix) != 1:
            shared += 1
            continue
        ps.append(p)
        prefix *= p
    rng.shuffle(ps)
    g_draws = u_draws = 0
    while True:
        g_draws += 1
        g = (1 << (par.G-1)) | rng.getrandbits(par.G-1)
        if gcd(g, prefix) == 1:
            break
    hs = [pow(p, -1, g) for p in ps]
    forbidden = set(hs)
    while True:
        u_draws += 1
        u = rng.randrange(1, g)
        if u not in forbidden:
            break
    counts = dict(coordinate_draws=draws, rejected_prime=primes,
                  rejected_shared_factor=shared, modulus_draws=g_draws,
                  shift_draws=u_draws)
    return tuple((h-u) % g for h in hs), Key(tuple(ps), g, u), counts


