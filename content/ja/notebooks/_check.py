# 🧰 書いたコードが正しいかを確かめる小さな道具です。このセルは変更せず、そのまま実行してください。
import copy
import random


def check(func, cases, name=None, show=5):
    """cases は (引数, 期待される答え) のリストです。引数は tuple で包んでください。"""
    name = name or getattr(func, "__name__", "この関数")
    wrong = 0
    for args, expected in cases:
        try:
            got = func(*copy.deepcopy(args))
        except NotImplementedError:
            print(f"✏️ {name} はまだ完成していません。書けたら、このセルをもう一度実行してください。")
            return False
        except Exception as error:  # エラーはやさしく伝える
            print(f"⚠️ {name}{_short(args)} の実行中にエラーが起きました：{type(error).__name__}: {error}")
            print("   大丈夫です。エラーメッセージがどの行を指しているか見て、ゆっくり探しましょう。")
            return False
        if got != expected:
            wrong += 1
            if wrong <= show:
                print(f"✗ {name}{_short(args)} は {expected!r} になるはずですが、{got!r} になりました")
    if wrong:
        print(f"あと少し：{len(cases)} 個のテストのうち {wrong} 個が期待と違いました。上の例と見比べて、ゆっくり探してみましょう。")
        return False
    print(f"✓ {name} は {len(cases)} 個のテストにすべて合格しました。よくできました！")
    return True


def random_cases(make_args, answer, count=200, seed=2026):
    """固定の乱数シードでテストを作ります：make_args(rng) が引数を作り、answer(*引数) が正しい答えを計算します。"""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        args = make_args(rng)
        cases.append((args, answer(*copy.deepcopy(args))))
    return cases


def _short(args):
    text = ", ".join(repr(a) for a in args)
    return f"({text})" if len(text) <= 60 else f"({text[:57]}...)"
