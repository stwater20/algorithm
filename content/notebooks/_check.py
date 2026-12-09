# 🧰 小幫手：用來檢查你寫的程式對不對。這一格不用修改，直接執行就好。
import copy
import random


def check(func, cases, name=None, show=5):
    """cases 是一串 (參數們, 期待的答案)，參數們用 tuple 包起來。"""
    name = name or getattr(func, "__name__", "這個函式")
    wrong = 0
    for args, expected in cases:
        try:
            got = func(*copy.deepcopy(args))
        except NotImplementedError:
            print(f"✏️ {name} 還沒有完成。寫好之後，再執行一次這一格就可以了。")
            return False
        except Exception as error:  # 把錯誤訊息說得溫和一點
            print(f"⚠️ 執行 {name}{_short(args)} 時發生了錯誤：{type(error).__name__}: {error}")
            print("   別擔心，看看錯誤訊息指到哪一行，慢慢找就好。")
            return False
        if got != expected:
            wrong += 1
            if wrong <= show:
                print(f"✗ {name}{_short(args)} 應該是 {expected!r}，但得到 {got!r}")
    if wrong:
        print(f"還差一點點：{len(cases)} 筆測試裡，有 {wrong} 筆和預期不一樣。對照上面的例子，慢慢找找看。")
        return False
    print(f"✓ {name} 通過全部 {len(cases)} 筆測試，做得很好！")
    return True


def random_cases(make_args, answer, count=200, seed=2026):
    """用固定的亂數種子產生測試：make_args(rng) 產生參數，answer(*參數) 算出正確答案。"""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        args = make_args(rng)
        cases.append((args, answer(*copy.deepcopy(args))))
    return cases


def _short(args):
    text = ", ".join(repr(a) for a in args)
    return f"({text})" if len(text) <= 60 else f"({text[:57]}...)"
