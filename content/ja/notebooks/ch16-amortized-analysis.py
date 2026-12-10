# %% [markdown]
# # 償却解析（Amortized Analysis）
#
# サイトの解説記事：[償却解析（Amortized Analysis）](https://algorithm.sectools.tw/ja/techniques/amortized-analysis/)
#
# 1. まずは数えてみる：一度にたくさん取り出せるスタック（multipop）
# 2. `increment` を書く：2 進カウンターに 1 を足し、反転したビットの数を返す
# 3. `DynamicArray` を書く：いっぱいになったら 2 倍、4 分の 1 まで減ったら縮める動的な表
# 4. チャレンジ：2 つのスタックでキューを作る（LeetCode 232 のタイプ）
# 5. チャレンジ：暖かくなるまであと何日？（LeetCode 739 のタイプ、単調スタック）

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは数えてみる：multipop つきのスタック
#
# このスタックには `push` と `pop` のほかに、`multipop(k)` という操作があります。一度に k 個取り出します（足りなければ全部取り出します）。
# 1 回の `multipop` だけを見ると、コストは n にもなり得ます。でも、どの要素も「入るのは 1 回、出るのは多くても 1 回」なので、
# 操作がどんな順番で並んでいても、n 回の操作の合計コストは 2n を超えません。これが**集計法**（aggregate analysis）です。

# %%
def run_stack_ops(ops):
    """一連の操作を実行し、実際のコストの合計を返します。push はコスト 1、pop と multipop は取り出す 1 個ごとにコスト 1 です。"""
    stack, cost = [], 0
    for op in ops:
        if op[0] == "push":
            stack.append(op[1])
            cost += 1
        else:
            k = 1 if op[0] == "pop" else op[1]
            popped = min(k, len(stack))
            del stack[len(stack) - popped:]
            cost += popped
    return cost


rng = random.Random(16)
for trial in range(5):
    ops = []
    for _ in range(1000):
        r = rng.random()
        ops.append(("push", 0) if r < 0.6 else ("pop",) if r < 0.8 else ("multipop", rng.randint(1, 50)))
    print(f"{trial + 1} 組目：1000 回の操作の合計コストは {run_stack_ops(ops)} で、2 × 1000 = 2000 を超えません")

# %% [markdown]
# ## 2. 2 進カウンター
#
# `bits` は 0 と 1 だけからなる list で、`bits[0]` が最下位ビットです。`increment(bits)` を書いてください。`bits` を直接書き換えて、表している数を 1 増やし
# （全部 1 のときは 0 に戻ります）、今回反転したビットの総数を返します。
#
# ヒント：最下位ビットから始めて、1 なら 0 に反転し（繰り上がり）、最初の 0 に出会ったらそれを 1 に反転して終わりです。

# %% site
def increment(bits):
    """bits（bits[0] が最下位ビット）が表す数に 1 を足し、反転したビットの数を返します。"""
    ### BEGIN SOLUTION
    i = 0
    while i < len(bits) and bits[i] == 1:
        bits[i] = 0                     # 1 を 0 に反転し、次のビットへ繰り上がる
        i += 1
    if i < len(bits):
        bits[i] = 1                     # 最初の 0 を 1 に反転して終わり
        return i + 1
    return i                            # 全部 1：オーバーフローして 0 に戻る
    ### END SOLUTION

# %%
def increment_report(bits):
    flips = increment(bits)
    return bits, flips


def increment_brute(bits):
    k = len(bits)
    value = sum(b << i for i, b in enumerate(bits))
    after = [((value + 1) % (1 << k)) >> i & 1 for i in range(k)]
    return after, sum(x != y for x, y in zip(bits, after))


check(increment_report, [
    (([0, 0, 0],), ([1, 0, 0], 1)),
    (([1, 1, 0],), ([0, 0, 1], 3)),
    (([1, 1, 1],), ([0, 0, 0], 3)),
    (([0, 1, 1, 0],), ([1, 1, 1, 0], 1)),
    (([1],), ([0], 1)),
], name="increment")
check(increment_report, random_cases(lambda rng: ([rng.randint(0, 1) for _ in range(rng.randint(1, 10))],), increment_brute), name="increment")

# %%
try:
    for n in [10, 100, 1000, 10000]:
        bits = [0] * 20
        total = sum(increment(bits) for _ in range(n))
        print(f"0 から {n:>5} 回足す：反転したビットは合計 {total:>5} 個、1 回あたり平均 {total / n:.4f} 個（いつも 2 より少ない）")
except NotImplementedError:
    print("✏️ 先に上の increment を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 3. 動的な表
#
# `DynamicArray` の `push` と `pop` を完成させてください。長さが容量と同じ list `slots` で「決まった大きさのメモリ」をまねし、
# `cost` に実際のコストを積み上げていきます。要素を 1 つ入れる・取り出すのはコスト 1、引っ越しのときに要素を 1 つ移すのもコスト 1 です。
#
# - `push(x)`：表がいっぱい（`num == capacity`）なら、先に容量を 2 倍にした新しい表に替え（容量 0 のときは 1 にします）、古い要素を移してから x を入れます。
# - `pop()`：最後の要素を取り出して返します。取り出したあと、`capacity > 1` で、しかも `num` が容量の 4 分の 1 以下（`4 * num <= capacity`）なら、
#   容量を半分にした新しい表に替えて、残りの要素を移します。

# %% site
class DynamicArray:
    def __init__(self):
        self.capacity = 0
        self.slots = []          # 長さはいつも capacity と同じ。使っていない場所は None
        self.num = 0             # いま入っている要素の数
        self.cost = 0            # 実際のコストの累計

    def _move_to(self, new_capacity):
        """新しい容量の表に替えて、いまの要素を移します（1 つ移すごとにコスト 1）。"""
        new_slots = [None] * new_capacity
        for i in range(self.num):
            new_slots[i] = self.slots[i]
        self.cost += self.num
        self.slots, self.capacity = new_slots, new_capacity

    def push(self, x):
        ### BEGIN SOLUTION
        if self.num == self.capacity:                 # いっぱい：2 倍の大きさの表へ引っ越す
            self._move_to(max(1, 2 * self.capacity))
        self.slots[self.num] = x
        self.num += 1
        self.cost += 1
        ### END SOLUTION

    def pop(self):
        ### BEGIN SOLUTION
        self.num -= 1
        x = self.slots[self.num]
        self.slots[self.num] = None
        self.cost += 1
        if self.capacity > 1 and 4 * self.num <= self.capacity:   # 4 分の 1 しか残っていない：半分に縮める
            self._move_to(self.capacity // 2)
        return x
        ### END SOLUTION

# %%
def table_report(ops):
    """一連の操作を実行し、(pop で取り出した値, 最後の中身, 最後の容量, 合計コスト) を返します。"""
    t = DynamicArray()
    popped = [t.pop() if op[0] == "pop" else t.push(op[1]) for op in ops]
    return [x for op, x in zip(ops, popped) if op[0] == "pop"], t.slots[:t.num], t.capacity, t.cost


def table_reference(ops):
    """別の書き方：数だけを記録して、実際には何も移さない。"""
    cap, data, cost, out = 0, [], 0, []
    for op in ops:
        if op[0] == "push":
            if len(data) == cap:
                cost += len(data)
                cap = max(1, 2 * cap)
            data.append(op[1])
            cost += 1
        else:
            out.append(data.pop())
            cost += 1
            if cap > 1 and 4 * len(data) <= cap:
                cost += len(data)
                cap //= 2
    return out, data, cap, cost


def make_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 60)):
        if size and rng.random() < 0.45:
            ops.append(("pop",))
            size -= 1
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(table_report, [
    (([],), ([], [], 0, 0)),
    (([("push", 7)],), ([], [7], 1, 1)),
    (([("push", 1), ("push", 2), ("push", 3)],), ([], [1, 2, 3], 4, 6)),
    (([("push", 1), ("push", 2), ("push", 3), ("pop",), ("pop",)],), ([3, 2], [1], 2, 9)),
    (([("push", 5), ("pop",)],), ([5], [], 1, 2)),
], name="DynamicArray")
check(table_report, random_cases(make_ops, table_reference), name="DynamicArray")

# %%
def within_three(ops):
    """操作がどんな順番でも、合計コストは 3 × 操作回数 を超えない。"""
    return table_report(ops)[3] <= 3 * len(ops)


check(within_three, random_cases(make_ops, lambda ops: True), name="合計コスト ≤ 3 × 操作回数")

# %% [markdown]
# ## 4. チャレンジ：2 つのスタックでキューを作る
#
# キューは「先入れ先出し」、スタックは「後入れ先出し」です。2 つのスタック（Python の list で、使えるのは `append` と `pop()` だけ）だけを使って、
# キューを作ってください。`push(x)` は列の最後に並べ、`pop()` は先頭の要素を取り出して返し、`peek()` は取り出さずに見るだけ、`empty()` は空かどうかを返します。
# これは LeetCode [232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/) のタイプの問題です。
#
# ヒント：新しい要素はいつも `inbox` に入れます。取り出したいとき、`outbox` が空なら `inbox` の中身を全部 `outbox` に移し替えます（順番がちょうど逆になります）。
# 一度にたくさん移し替えるのは高くつきそうに見えますが、どの要素も一生のうちに移し替えられるのは多くても 1 回なので、各操作の償却コストは O(1) です。
# 移し替えるときは、移した個数を `self.moves` に足してください。テストは、それが push の回数を超えないことを確かめます。

# %%
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
        self.moves = 0                     # inbox から outbox へ移し替えた要素の総数

    def push(self, x):
        ### BEGIN SOLUTION
        self.inbox.append(x)
        ### END SOLUTION

    def _refill(self):
        ### BEGIN SOLUTION
        if not self.outbox:                # outbox が空のときだけ移すので、順番が乱れない
            while self.inbox:
                self.outbox.append(self.inbox.pop())
                self.moves += 1
        ### END SOLUTION

    def pop(self):
        self._refill()
        return self.outbox.pop()

    def peek(self):
        self._refill()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox

# %%
from collections import deque


def queue_report(ops):
    """(pop・peek・empty それぞれの結果, moves が push の回数を超えなかったか) を返します。"""
    q, out = TwoStackQueue(), []
    for op in ops:
        if op[0] == "push":
            q.push(op[1])
        else:
            out.append(getattr(q, op[0])())
    pushes = sum(op[0] == "push" for op in ops)
    return out, q.moves <= pushes


def queue_reference(ops):
    d, out = deque(), []
    for op in ops:
        if op[0] == "push":
            d.append(op[1])
        elif op[0] == "pop":
            out.append(d.popleft())
        elif op[0] == "peek":
            out.append(d[0])
        else:
            out.append(not d)
    return out, True


def make_queue_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 40)):
        r = rng.random()
        if size and r < 0.35:
            ops.append(("pop",))
            size -= 1
        elif size and r < 0.5:
            ops.append(("peek",))
        elif r < 0.55:
            ops.append(("empty",))
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(queue_report, [
    (([("empty",)],), ([True], True)),
    (([("push", 1), ("pop",), ("push", 2), ("push", 3), ("pop",), ("peek",), ("empty",)],), ([1, 2, 3, False], True)),
    (([("push", 4), ("push", 8), ("peek",), ("pop",), ("push", 15), ("pop",), ("pop",), ("empty",)],), ([4, 4, 8, 15, True], True)),
], name="TwoStackQueue")
check(queue_report, random_cases(make_queue_ops, queue_reference), name="TwoStackQueue")

# %% [markdown]
# ## 5. チャレンジ：暖かくなるまであと何日？
#
# 毎日の気温 `temps` が与えられます。i 番目の数が「i 日目から数えて、もっと高い気温の日が来るまであと何日待つか」になっている list を返してください。そんな日が来なければ 0 です。
# これは LeetCode [739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) のタイプの問題です。
#
# ヒント：スタックで「まだもっと暖かい日に出会っていない日」を覚えておきます（下から上へ気温が低くなっていきます）。新しい日が来たら、スタックの一番上にある、その日より寒い日を次々に取り出します。
# 取り出した日の答えは 2 つの日の差です。while ループは何回も回りそうに見えますが、どの日もスタックに入るのは 1 回、出るのも多くて 1 回なので、合計は O(n) です。これがまさに集計法です。

# %%
def days_until_warmer(temps):
    """各日について、もっと高い気温の日まであと何日待つかを返します（来なければ 0）。"""
    ### BEGIN SOLUTION
    answer = [0] * len(temps)
    waiting = []                                   # まだ待っている日（添字）。気温は下から上へ低くなる
    for day, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:  # 今日のほうが暖かい：待っていた日はここで報われる
            prev = waiting.pop()
            answer[prev] = day - prev
        waiting.append(day)
    return answer
    ### END SOLUTION

# %%
def warmer_brute(temps):
    n = len(temps)
    return [next((j - i for j in range(i + 1, n) if temps[j] > temps[i]), 0) for i in range(n)]


check(days_until_warmer, [
    (([],), []),
    (([25],), [0]),
    (([20, 21, 22],), [1, 1, 0]),
    (([22, 21, 20],), [0, 0, 0]),
    (([18, 16, 17, 16, 19, 18],), [4, 1, 2, 1, 0, 0]),
    (([24, 24, 25],), [2, 1, 0]),
])
check(days_until_warmer, random_cases(lambda rng: ([rng.randint(10, 20) for _ in range(rng.randint(0, 30))],), warmer_brute))

# %%
import time

try:
    temps = [random.randint(0, 40) for _ in range(200000)]
    start = time.perf_counter()
    days_until_warmer(temps)
    print(f"20 万日分の気温でも、かかったのはたった {(time.perf_counter() - start) * 1000:.0f} ミリ秒：どの日もスタックに出入りするのは多くて 1 回ずつです。")
except NotImplementedError:
    print("✏️ 先に上の days_until_warmer を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - この章専用の解答例はありませんが、「単調スタック」と「2 つのスタックで作るキュー」はどちらも LeetCode でとてもよく見かけるタイプです。償却の目でもう一度見直してみるのにぴったりです。
# - 次のノートブックは `ch17-augmenting-data-structures.ipynb` です。おなじみのデータ構造に少しだけ情報を足すと、もっといろいろな問いに答えられるようになります。
