"""
LeetCode 701. Insert into a Binary Search Tree
題目連結：https://leetcode.com/problems/insert-into-a-binary-search-tree/
用到的演算法：二元搜尋樹的插入（搜尋到找不到為止）
網站教學：https://algorithm.sectools.tw/data-structures/binary-search-trees/

題目在問什麼（用我們自己的話）：
    給你一棵二元搜尋樹的根和一個樹裡還沒有的值，把這個值放進樹裡，回傳插入後的根。
    只要結果還是一棵二元搜尋樹就可以。

解題想法：
    插入就是「搜尋到找不到為止」：從根往下走，比目前節點小就往左、大就往右；
    當要走的那一邊是空的，就把新節點掛在那裡。新節點一定成為一片葉子，
    其他節點都不用移動，所以原本的大小關係完全不受影響。
    樹原本是空的時候，新節點直接成為根。用迴圈往下走，樹很深也不怕遞迴上限。

時間複雜度：O(h)，h 是樹高；空間複雜度：O(1)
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
    def insertIntoBST(self, root: Optional[TreeNode], val: int) -> Optional[TreeNode]:
        new = TreeNode(val)
        if root is None:
            return new                      # 空樹：新節點就是根
        node = root
        while True:
            if val < node.val:
                if node.left is None:       # 左邊有空位，掛上去
                    node.left = new
                    return root
                node = node.left
            else:
                if node.right is None:      # 右邊有空位，掛上去
                    node.right = new
                    return root
                node = node.right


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


def _to_values(root: Optional[TreeNode]) -> List[Optional[int]]:
    """把二元樹轉回 LeetCode 的層序格式（最後面多餘的 None 會去掉）。"""
    values, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            values.append(None)
            continue
        values.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while values and values[-1] is None:
        values.pop()
    return values


def _inorder(root: Optional[TreeNode]) -> List[int]:
    out, stack, node = [], [], root
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.val)
        node = node.right
    return out


def _links(root: Optional[TreeNode]) -> set:
    """樹上所有「父親 → 孩子」的連結，用來確認插入沒有動到原本的結構。"""
    out, todo = set(), [root] if root is not None else []
    while todo:
        node = todo.pop()
        for side in ("left", "right"):
            child = getattr(node, side)
            if child is not None:
                out.add((node.val, side, child.val))
                todo.append(child)
    return out


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert _to_values(sol.insertIntoBST(None, 5)) == [5]                         # 空樹
    assert _to_values(sol.insertIntoBST(_build_tree([4, 2, 7, 1, 3]), 5)) == [4, 2, 7, 1, 3, 5]
    assert _to_values(sol.insertIntoBST(_build_tree([4, 2, 7, 1, 3]), 0)) == [4, 2, 7, 1, 3, None, None, 0]
    assert _to_values(sol.insertIntoBST(_build_tree([10]), 20)) == [10, None, 20]
    assert _to_values(sol.insertIntoBST(_build_tree([10]), -20)) == [10, -20]

    # 2. 隨機測試：插入後中序走訪正確、原本的連結全部保留、只多了一條通往新葉子的連結
    rng = random.Random(701)
    for _ in range(500):
        values = rng.sample(range(-100, 100), rng.randint(0, 30))
        root = None
        for v in values:
            root = sol.insertIntoBST(root, v)
        new_val = rng.choice([v for v in range(-100, 100) if v not in values])
        before = _links(root)
        root = sol.insertIntoBST(root, new_val)
        assert _inorder(root) == sorted(values + [new_val])
        after = _links(root)
        assert before <= after and len(after) == len(before) + (1 if values else 0)
        assert not any(p == new_val for p, _, _ in after)                         # 新節點是葉子

    # 3. 很深的樹：依序插入 3000 個遞增的值，長成一條往右的鏈（比 Python 預設的遞迴上限 1000 還深），迴圈寫法不怕
    root = None
    node_count = 3000
    for v in range(node_count):
        root = sol.insertIntoBST(root, v)
    root = sol.insertIntoBST(root, node_count)
    assert _inorder(root) == list(range(node_count + 1))

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
