"""
LeetCode 98. Validate Binary Search Tree
題目連結：https://leetcode.com/problems/validate-binary-search-tree/
用到的演算法：二元搜尋樹的中序走訪（用堆疊的迴圈版）
網站教學：https://algorithm.sectools.tw/data-structures/binary-search-trees/

題目在問什麼（用我們自己的話）：
    給你一棵二元樹，判斷它是不是一棵「嚴格」的二元搜尋樹：
    每個節點左子樹裡的值都比它小、右子樹裡的值都比它大，一樣大也不行。

解題想法：
    最容易犯的錯，是只檢查「左孩子比我小、右孩子比我大」。規則管的是整棵子樹，
    孫子、曾孫跑錯邊也要抓出來。
    最乾淨的判斷方法來自二元搜尋樹最重要的性質：它的中序走訪（左子樹、自己、右子樹）一定由小到大排好；
    反過來，中序走訪嚴格遞增的二元樹，也一定是二元搜尋樹。
    所以只要做一次中序走訪，邊走邊和「上一個輸出的值」比較，一旦沒有變大就回傳 False。
    走訪用自己的堆疊來做，樹長成一條很長的鏈時，也不會碰到 Python 的遞迴深度上限。

時間複雜度：O(n)；空間複雜度：O(h)，h 是樹高（堆疊裡最多放一條從根往下的路）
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
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack = []
        prev = None                     # 中序走訪上一個輸出的值
        node = root
        while stack or node is not None:
            while node is not None:     # 先一路往左走到底，沿路的節點都先記在堆疊裡
                stack.append(node)
                node = node.left
            node = stack.pop()          # 左邊都處理完了，輪到這個節點
            if prev is not None and node.val <= prev:
                return False            # 沒有比上一個大：不是嚴格遞增
            prev = node.val
            node = node.right           # 接著處理它的右子樹
        return True


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """依照 LeetCode 的層序格式（例如 [5, 1, 4, None, None, 3, 6]，沒有節點的位置寫 None）建出二元樹。"""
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


def _all_values(root: Optional[TreeNode]) -> List[int]:
    if root is None:
        return []
    return _all_values(root.left) + [root.val] + _all_values(root.right)


def _brute_force(root: Optional[TreeNode]) -> bool:
    """直接照定義檢查：每個節點都要比整棵左子樹大、比整棵右子樹小。O(n²)，但不會錯。"""
    if root is None:
        return True
    if any(v >= root.val for v in _all_values(root.left)):
        return False
    if any(v <= root.val for v in _all_values(root.right)):
        return False
    return _brute_force(root.left) and _brute_force(root.right)


def _random_tree(rng: random.Random, n: int, valid: bool) -> Optional[TreeNode]:
    """隨機長出一棵 n 個節點的樹。valid=True 時照中序填入嚴格遞增的值，一定是合法的二元搜尋樹。"""
    if n == 0:
        return None
    root = TreeNode()
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = TreeNode()
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    if valid:
        values = iter(sorted(rng.sample(range(-50, 50), n)))
        stack, node = [], root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            node.val = next(values)
            node = node.right
    else:
        todo = [root]
        while todo:
            node = todo.pop()
            node.val = rng.randint(-5, 5)
            todo += [c for c in (node.left, node.right) if c is not None]
    return root


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.isValidBST(None) is True                                   # 空樹
    assert sol.isValidBST(_build_tree([1])) is True                       # 只有一個節點
    assert sol.isValidBST(_build_tree([2, 1, 3])) is True
    assert sol.isValidBST(_build_tree([50, 30, 70, 20, 60])) is False     # 60 跑進了 50 的左子樹（陷阱）
    assert sol.isValidBST(_build_tree([10, 5, 15, None, None, 6, 20])) is False  # 6 跑進了 10 的右子樹
    assert sol.isValidBST(_build_tree([2, 2, 2])) is False                # 一樣大不算
    assert sol.isValidBST(_build_tree([1, 1])) is False
    assert sol.isValidBST(_build_tree([1, None, 1])) is False
    assert sol.isValidBST(_build_tree([-2147483648, None, 2147483647])) is True  # 極端值也要正確
    assert sol.isValidBST(_build_tree([0, -1])) is True                   # 0 不能被當成「沒有上一個」

    # 2. 隨機測試：和照定義檢查的暴力解比對
    rng = random.Random(98)
    for _ in range(600):
        n = rng.randint(0, 25)
        root = _random_tree(rng, n, valid=rng.random() < 0.5)
        assert sol.isValidBST(root) == _brute_force(root)

    # 3. 很深的樹（一路往右 20000 層）：迴圈寫法不怕遞迴上限
    root = TreeNode(0)
    node = root
    for v in range(1, 20000):
        node.right = TreeNode(v)
        node = node.right
    assert sol.isValidBST(root) is True
    node.right = TreeNode(5)                                              # 最深的地方放一個太小的值
    assert sol.isValidBST(root) is False

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
