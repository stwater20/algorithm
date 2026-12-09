"""
LeetCode 230. Kth Smallest Element in a BST
題目連結：https://leetcode.com/problems/kth-smallest-element-in-a-bst/
用到的演算法：二元搜尋樹的中序走訪（走到第 k 個就停下來）
網站教學：https://algorithm.sectools.tw/data-structures/binary-search-trees/

題目在問什麼（用我們自己的話）：
    給你一棵二元搜尋樹和一個整數 k（從 1 開始數），回傳樹裡第 k 小的值。

解題想法：
    二元搜尋樹的中序走訪會由小到大輸出所有的值，所以第 k 個輸出的就是答案。
    不需要把整棵樹走完：用堆疊做中序走訪，每輸出一個就把 k 減 1，減到 0 就立刻回傳。
    這樣只會碰到「最小的 k 個節點」再加上一路往左走的那條路，大約是 O(h + k)。

    延伸：如果樹會一直被修改、又要反覆問第 k 小，可以在每個節點多記一個「子樹大小」，
    就能在 O(h) 內直接往下找到答案。這個做法叫做順序統計樹，網站的「擴充資料結構」那一章有完整的介紹：
    https://algorithm.sectools.tw/advanced-ds/augmenting/

時間複雜度：O(h + k)，h 是樹高；空間複雜度：O(h)
"""
from collections import deque
from typing import List, Optional


# LeetCode 已經幫我們定義好 TreeNode，提交時不需要複製這一段；
# 寫在這裡，只是為了在自己的電腦上也能執行。
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack = []
        node = root
        while stack or node is not None:
            while node is not None:     # 先一路往左走到底：更小的值都在左邊
                stack.append(node)
                node = node.left
            node = stack.pop()          # 這是「下一個」由小到大輸出的節點
            k -= 1
            if k == 0:
                return node.val         # 第 k 個輸出的，就是第 k 小
            node = node.right
        raise ValueError("k 比樹裡的節點數還要大")


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """依照 LeetCode 的層序格式（沒有節點的位置寫 None）建出二元樹。"""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def _insert(root: Optional[TreeNode], val: int) -> TreeNode:
    """一般的二元搜尋樹插入（用迴圈），測試時用來建樹。"""
    new = TreeNode(val)
    if root is None:
        return new
    node = root
    while True:
        side = "left" if val < node.val else "right"
        if getattr(node, side) is None:
            setattr(node, side, new)
            return root
        node = getattr(node, side)


def _brute_force(values: List[int], k: int) -> int:
    """最直接的做法：全部排好，拿第 k 個。"""
    return sorted(values)[k - 1]


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.kthSmallest(_build_tree([7]), 1) == 7                         # 只有一個節點
    tree = _build_tree([5, 3, 8, 2, 4, 7, 9, 1])
    assert [sol.kthSmallest(tree, k) for k in range(1, 9)] == [1, 2, 3, 4, 5, 7, 8, 9]
    assert sol.kthSmallest(_build_tree([2, 1]), 2) == 2                      # 答案是根
    assert sol.kthSmallest(_build_tree([1, None, 2, None, 3]), 3) == 3       # 一路往右的鏈
    assert sol.kthSmallest(_build_tree([3, 2, None, 1]), 1) == 1             # 一路往左的鏈
    assert sol.kthSmallest(_build_tree([0, -5, 5]), 1) == -5                 # 負數

    # 2. 隨機測試：隨機的值依序插入，和「全部排好再拿第 k 個」比對
    rng = random.Random(230)
    for _ in range(500):
        values = rng.sample(range(-100, 100), rng.randint(1, 40))
        root = None
        for v in values:
            root = _insert(root, v)
        k = rng.randint(1, len(values))
        assert sol.kthSmallest(root, k) == _brute_force(values, k), (values, k)

    # 3. 很深的樹（根是 20000，一路往左遞減 20000 層）：迴圈寫法不怕遞迴上限
    root = TreeNode(20000)
    node = root
    for v in range(19999, 0, -1):
        node.left = TreeNode(v)
        node = node.left
    assert sol.kthSmallest(root, 1) == 1
    assert sol.kthSmallest(root, 20000) == 20000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
