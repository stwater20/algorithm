"""
排序模板：合併排序、三路快速排序、計數排序、多鍵排序、逆序數
相關教學：https://algorithm.sectools.tw/sorting/merge-sort/
          https://algorithm.sectools.tw/sorting/quick-sort/

什麼時候用：
    平常直接用 sorted() 或 list.sort() 就好：它是穩定的 O(n log n)，又是用 C 寫的，非常快。
    這個檔案是給「排序的過程本身就是答案」的題目，例如合併時順便數逆序數、
    值的範圍很小想做到 O(n + k)，或是要自訂「誰排前面」的規則。

複雜度（時間 / 空間）：
    merge_sort_count    O(n log n)    O(n)        穩定、不用遞迴，順便數逆序數
    quick_sort          O(n log n)    O(log n)    期望值；隨機 pivot，重複值很多也不會變慢
    counting_sort       O(n + k)      O(n + k)    k 是值的範圍大小

用法：merge_sort([("b", 2), ("a", 2)], key=lambda p: p[1])  # 相等時保持原本順序
"""
import random
from functools import cmp_to_key
from typing import Callable, List, Optional, Tuple


# ------------------------------------------------------------
# 1. 合併排序（由下而上、穩定），順便數逆序數
# ------------------------------------------------------------
def merge_sort_count(a: List, key: Optional[Callable] = None) -> Tuple[List, int]:
    """由下而上的合併排序（穩定），回傳 (排好的新串列, 逆序數)。

    逆序數：有幾對 i < j 但 a[i] 的鍵 > a[j] 的鍵；它也等於「只能交換相鄰的兩個數時，
    最少要交換幾次才能排好」。做法是先把長度 1 的小段兩兩合併，再合併長度 2、4、8……的段落。
    """
    src = [(key(x) if key else x, x) for x in a]    # 先算好每個元素的鍵，合併時只比鍵
    n = len(src)
    dst = src[:]
    inversions = 0
    width = 1
    while width < n:
        for lo in range(0, n, 2 * width):
            mid, hi = min(lo + width, n), min(lo + 2 * width, n)
            i, j = lo, mid
            for t in range(lo, hi):
                # 「相等時拿左邊」正是穩定的關鍵：原本排在前面的，合併後還是在前面
                if i < mid and (j >= hi or src[i][0] <= src[j][0]):
                    dst[t] = src[i]
                    i += 1
                else:
                    # 右段的 src[j] 比左段還沒放的 mid - i 個元素都小，而它們都排在它前面
                    inversions += mid - i
                    dst[t] = src[j]
                    j += 1
        src, dst = dst, src         # 這一輪的結果，變成下一輪要合併的材料
        width *= 2
    return [x for _, x in src], inversions


def merge_sort(a: List, key: Optional[Callable] = None) -> List:
    """只要排好的結果；用法和 sorted(a, key=...) 一樣。"""
    return merge_sort_count(a, key)[0]


def count_inversions(a: List) -> int:
    """只要逆序數。"""
    return merge_sort_count(a)[1]


# ------------------------------------------------------------
# 2. 隨機三路快速排序（用自己的堆疊，不會碰到遞迴深度上限）
# ------------------------------------------------------------
def quick_sort(a: List) -> None:
    """直接修改 a。三路切分把「等於 pivot」的元素集中在中間，之後就不用再處理它們。"""
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = a[random.randint(lo, hi)]   # 隨機選 pivot，避開「已經排好」造成的最壞情況
        lt, i, gt = lo, lo, hi
        # 過程中維持：a[lo:lt] < pivot、a[lt:i] == pivot、a[gt+1:hi+1] > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1             # 換過來的數還沒看過，所以 i 不動
            else:
                i += 1
        # 先放長的、再放短的：短的那段會先被拿出來處理，堆疊裡最多只會有 O(log n) 筆
        if lt - lo > hi - gt:
            stack += [(lo, lt - 1), (gt + 1, hi)]
        else:
            stack += [(gt + 1, hi), (lo, lt - 1)]


# ------------------------------------------------------------
# 3. 計數排序：值都是範圍不大的整數時
# ------------------------------------------------------------
def counting_sort(a: List[int], lo: int, hi: int) -> List[int]:
    """a 裡的值都在 [lo, hi] 之間。先數每個值出現幾次，再由小到大寫回去。"""
    count = [0] * (hi - lo + 1)
    for x in a:
        count[x - lo] += 1
    out = []
    for offset, c in enumerate(count):
        out.extend([lo + offset] * c)
    return out


# ------------------------------------------------------------
# 4. 多個鍵的排序：key= 與 functools.cmp_to_key
# ------------------------------------------------------------
def by_score_desc_then_name(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """(名字, 分數)：分數由高到低，分數相同時名字依字典順序。"""
    # 數字想要由大到小，在 key 裡加負號就好；tuple 會從第一個欄位開始比
    return sorted(records, key=lambda r: (-r[1], r[0]))


def by_name_desc_then_score(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """名字由大到小、名字相同時分數由小到大。字串不能加負號，改用兩次穩定排序。"""
    out = sorted(records, key=lambda r: r[1])         # 先排「次要」的鍵
    out.sort(key=lambda r: r[0], reverse=True)       # 再排主要的鍵；reverse=True 也是穩定的
    return out


def largest_concatenation(nums: List[int]) -> str:
    """把非負整數接成最大的數字字串，例如 [3, 30, 34] 變成 "34330"。"""
    def compare(x: str, y: str) -> int:
        # 回傳負數代表 x 要排前面：比較「x 接 y」和「y 接 x」哪個比較大
        if x + y == y + x:
            return 0
        return -1 if x + y > y + x else 1

    result = "".join(sorted(map(str, nums), key=cmp_to_key(compare)))
    return "0" if result.startswith("0") else result   # 全部都是 0 時，只留一個 0


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
def _self_test() -> None:
    assert merge_sort([]) == [] and counting_sort([], 0, 5) == [] and count_inversions([]) == 0
    scores = [("bo", 90), ("al", 85), ("cy", 90)]
    assert by_score_desc_then_name(scores) == [("bo", 90), ("cy", 90), ("al", 85)]
    assert by_name_desc_then_score([("a", 2), ("b", 9), ("a", 1)]) == [("b", 9), ("a", 1), ("a", 2)]
    assert largest_concatenation([3, 30, 34, 5, 9]) == "9534330"
    assert largest_concatenation([0, 0]) == "0"
    assert count_inversions([2, 4, 1, 3, 5]) == 3 and count_inversions([5, 4, 3, 2, 1]) == 10

    rng = random.Random(912)
    for _ in range(400):
        n = rng.randint(0, 60)
        a = [rng.randint(-5, 5) for _ in range(n)]          # 範圍小，故意製造很多重複值
        assert merge_sort(a) == sorted(a)
        b = a[:]
        quick_sort(b)
        assert b == sorted(a)
        assert counting_sort(a, -5, 5) == sorted(a)
        brute = sum(1 for i in range(n) for j in range(i + 1, n) if a[i] > a[j])
        assert count_inversions(a) == brute
        # 穩定性：只用第一個欄位排序，第二個欄位（原本的位置）在相同鍵之間要維持遞增
        pairs = [(x, i) for i, x in enumerate(a)]
        assert merge_sort(pairs, key=lambda p: p[0]) == sorted(pairs, key=lambda p: p[0])
        records = [(rng.choice("abc"), rng.randint(0, 3)) for _ in range(rng.randint(0, 8))]
        want = sorted(records, key=lambda r: (r[0], -r[1]), reverse=True)
        assert by_name_desc_then_score(records) == want

    big = list(range(20000, 0, -1)) + [7] * 20000           # 已經排好（反過來）＋大量重複
    quick_sort(big)
    assert big == sorted(big)


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
