"""
常用資料結構模板：heapq、單調堆疊、單調佇列、前綴和、Fenwick 樹，以及 collections 速查
相關教學：https://algorithm.sectools.tw/sorting/heapsort/
          https://algorithm.sectools.tw/data-structures/elementary/

什麼時候用：
    「一直要拿最小 / 最大的」用堆積；「右邊第一個比我大的」用單調堆疊；
    「每個視窗的最大值」用單調佇列；「很多次區間和」用前綴和；區間和中間還會改值，就用 Fenwick 樹。

複雜度（時間 / 空間）：
    heappush / heappop           O(log n)      O(1)
    top_k_largest                O(n log k)    O(k)
    merge_k_sorted               O(N log k)    O(N)    N 是所有串列的總長度
    next_greater                 O(n)          O(n)    每個位置最多進出堆疊一次
    sliding_window_max           O(n)          O(k)
    build_prefix / rect_sum      O(n)          O(n)    建表之後，每次查詢 O(1)
    Fenwick add / prefix_sum     O(log n)      O(n)

用法：fw = Fenwick(10); fw.add(3, 5); fw.range_sum(0, 4)   # 5
"""
import heapq
from collections import deque
from typing import List


# ------------------------------------------------------------
# 1. heapq：Python 只有最小堆積，heap[0] 永遠是最小值
# ------------------------------------------------------------
#   heapq.heappush(heap, x)              放進去，O(log n)
#   heapq.heappop(heap)                  拿出最小的，O(log n)
#   heapq.heapify(nums)                  把現成的串列原地變成堆積，O(n)
#   heappush(heap, -x) / -heappop(heap)  最大堆積：放進去時取負號，拿出來再取一次負號
#   heappush(heap, (pri, idx, item))     tuple 從第一個欄位開始比；中間放編號，就不會比到 item
def top_k_largest(nums: List[int], k: int) -> List[int]:
    """最大的 k 個數，由大到小。維持一個大小為 k 的最小堆積，堆頂就是「目前第 k 大」的門檻。"""
    if k <= 0:
        return []
    heap = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)      # 先拿掉堆頂再放入 x，比分開做快
    return sorted(heap, reverse=True)       # 同樣的事情也可以寫 heapq.nlargest(k, nums)


def merge_k_sorted(lists: List[List[int]]) -> List[int]:
    """合併 k 個已經排好序的串列。堆積裡放 (值, 第幾個串列, 在那個串列的位置)。"""
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        val, i, j = heapq.heappop(heap)
        out.append(val)
        if j + 1 < len(lists[i]):           # 補上同一個串列的下一個數
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out                              # 只要結果的話，list(heapq.merge(*lists)) 也可以


# ------------------------------------------------------------
# 2. 單調堆疊與單調佇列
# ------------------------------------------------------------
def next_greater(nums: List[int]) -> List[int]:
    """ans[i]：nums[i] 右邊第一個比它大的數的位置，沒有就是 -1。"""
    ans = [-1] * len(nums)
    stack = []                  # 還在等答案的位置；由底到頂，對應的值不會變大
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = i            # x 就是它們在等的「右邊第一個更大的數」
        stack.append(i)
    return ans


def sliding_window_max(nums: List[int], k: int) -> List[int]:
    """每個長度為 k 的連續視窗裡的最大值。"""
    dq = deque()                # 存位置；對應的值由前到後遞減，所以最前面就是視窗的最大值
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()            # 不比 x 大又比 x 早離開視窗，它再也不可能是最大值了
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()        # 最前面的位置已經滑出視窗
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


# ------------------------------------------------------------
# 3. 前綴和（一維、二維）：都用左閉右開
# ------------------------------------------------------------
def build_prefix(nums: List[int]) -> List[int]:
    """prefix[i] 是前 i 個數的和；nums[l:r] 的總和 = prefix[r] - prefix[l]。"""
    prefix = [0] * (len(nums) + 1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x
    return prefix


def build_prefix_2d(grid: List[List[int]]) -> List[List[int]]:
    """P[r][c] 是左上角 r 列 × c 行那一塊的總和。"""
    rows, cols = len(grid), (len(grid[0]) if grid else 0)
    P = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            # 上面那塊 + 左邊那塊 - 被算了兩次的左上角 + 自己
            P[r + 1][c + 1] = P[r][c + 1] + P[r + 1][c] - P[r][c] + grid[r][c]
    return P


def rect_sum(P: List[List[int]], r1: int, c1: int, r2: int, c2: int) -> int:
    """第 r1 到 r2-1 列、第 c1 到 c2-1 行這個長方形的總和。"""
    return P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]


# ------------------------------------------------------------
# 4. Fenwick 樹（binary indexed tree）：單點加值、前綴和
# ------------------------------------------------------------
class Fenwick:
    """對外用 0 開始的索引；內部用 1 開始，i & (-i)（最低位的 1）的跳法才會成立。"""

    def __init__(self, n: int) -> None:
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i: int, delta: int) -> None:
        """nums[i] += delta。"""
        i += 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & (-i)       # 加上最低位的 1：跳到下一個「管得到 i」的格子

    def prefix_sum(self, i: int) -> int:
        """nums[0] + ... + nums[i-1]。"""
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & (-i)       # 去掉最低位的 1：跳到前一段
        return total

    def range_sum(self, left: int, right: int) -> int:
        """nums[left:right] 的總和。"""
        return self.prefix_sum(right) - self.prefix_sum(left)


# ------------------------------------------------------------
# 5. collections 速查
# ------------------------------------------------------------
#   Counter：數數量
#     cnt = Counter("banana")       → a 出現 3 次、n 出現 2 次、b 出現 1 次
#     cnt.most_common(2)            → [('a', 3), ('n', 2)]
#     cnt["z"]                      → 0（沒出現過的鍵會回傳 0，不會丟出錯誤）
#     Counter(s) == Counter(t)      → s、t 由完全相同的字母組成（字母重組）
#   defaultdict：第一次碰到某個鍵時，自動放好初始值
#     graph = defaultdict(list); graph[u].append(v)
#     freq = defaultdict(int); freq[x] += 1
#   deque：兩端都能 O(1) 放入、取出（list.pop(0) 是 O(n)，拿來當佇列會很慢）
#     dq.append(x) / dq.appendleft(x) / dq.pop() / dq.popleft()
#     deque(maxlen=k)               → 只保留最後放進來的 k 個


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert top_k_largest([5, 1, 9, 3, 7], 3) == [9, 7, 5] and top_k_largest([1], 0) == []
    assert merge_k_sorted([[1, 4], [], [2, 3, 9]]) == [1, 2, 3, 4, 9]
    assert next_greater([2, 1, 2, 4, 3]) == [3, 2, 3, -1, -1]
    assert sliding_window_max([1, 3, -1, -3, 5, 3], 3) == [3, 3, 5, 5]
    heap = [-x for x in [3, 8, 1]]          # 最大堆積：全部取負號
    heapq.heapify(heap)
    assert [-heapq.heappop(heap) for _ in range(3)] == [8, 3, 1]

    rng = random.Random(239)
    for _ in range(300):
        n = rng.randint(0, 20)
        nums = [rng.randint(-5, 5) for _ in range(n)]
        k = rng.randint(0, n + 1)
        assert top_k_largest(nums, k) == sorted(nums, reverse=True)[:k]
        lists = [sorted(rng.sample(range(20), rng.randint(0, 4))) for _ in range(rng.randint(0, 4))]
        assert merge_k_sorted(lists) == sorted(x for lst in lists for x in lst)
        assert next_greater(nums) == [next((j for j in range(i + 1, n) if nums[j] > nums[i]), -1)
                                      for i in range(n)]
        if 1 <= k <= n:
            assert sliding_window_max(nums, k) == [max(nums[i:i + k]) for i in range(n - k + 1)]
        # 前綴和與 Fenwick 樹：先比對一次，再隨機改值，Fenwick 樹的區間和要跟著變
        prefix, fw = build_prefix(nums), Fenwick(n)
        for i, x in enumerate(nums):
            fw.add(i, x)
        left, right = sorted(rng.choices(range(n + 1), k=2))
        assert prefix[right] - prefix[left] == fw.range_sum(left, right) == sum(nums[left:right])
        for _ in range(10 if n else 0):
            i, d = rng.randrange(n), rng.randint(-3, 3)
            nums[i] += d
            fw.add(i, d)
            left, right = sorted(rng.choices(range(n + 1), k=2))
            assert fw.range_sum(left, right) == sum(nums[left:right])
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        grid = [[rng.randint(-5, 5) for _ in range(cols)] for _ in range(rows)]
        P = build_prefix_2d(grid)
        r1, c1 = rng.randint(0, rows), rng.randint(0, cols)
        r2, c2 = rng.randint(r1, rows), rng.randint(c1, cols)
        assert rect_sum(P, r1, c1, r2, c2) == sum(sum(row[c1:c2]) for row in grid[r1:r2])


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
