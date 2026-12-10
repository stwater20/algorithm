# 🧰 A small helper that checks whether your code is right. You do not need to change this cell; just run it.
import copy
import random


def check(func, cases, name=None, show=5):
    """cases is a list of (arguments, expected answer); wrap the arguments in a tuple."""
    name = name or getattr(func, "__name__", "this function")
    wrong = 0
    for args, expected in cases:
        try:
            got = func(*copy.deepcopy(args))
        except NotImplementedError:
            print(f"✏️ {name} is not finished yet. Once you have written it, just run this cell again.")
            return False
        except Exception as error:  # put the error gently
            print(f"⚠️ Something went wrong while running {name}{_short(args)}: {type(error).__name__}: {error}")
            print("   Don't worry. See which line the message points to, and take your time.")
            return False
        if got != expected:
            wrong += 1
            if wrong <= show:
                print(f"✗ {name}{_short(args)} should be {expected!r}, but got {got!r}")
    if wrong:
        print(f"Almost there: {wrong} of {len(cases)} tests differ from what was expected. Compare with the examples above and look closely.")
        return False
    print(f"✓ {name} passed all {len(cases)} tests. Well done!")
    return True


def random_cases(make_args, answer, count=200, seed=2026):
    """Make tests with a fixed random seed: make_args(rng) builds the arguments, answer(*arguments) computes the right answer."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        args = make_args(rng)
        cases.append((args, answer(*copy.deepcopy(args))))
    return cases


def _short(args):
    text = ", ".join(repr(a) for a in args)
    return f"({text})" if len(text) <= 60 else f"({text[:57]}...)"
