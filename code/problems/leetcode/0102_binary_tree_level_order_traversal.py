"""
LeetCode 102. Binary Tree Level Order Traversal
題目連結：https://leetcode.com/problems/binary-tree-level-order-traversal/
用到的演算法：廣度優先搜尋（BFS，一次處理一整層）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    把二元樹的節點值，按照一層一層、每一層由左到右的順序收集起來，每一層放成一個串列。

解題想法：
    BFS 本來就會一圈一圈往外擴散，套用到樹上，一圈剛好就是一層。
    關鍵的小技巧是：每一輪開始時，先記下佇列裡有幾個節點，那正好是「這一層」的全部節點。
    把這幾個節點依序取出、記下它們的值，同時把它們的左、右孩子放到佇列後面；
    這一輪結束時，佇列裡留下的就剛好是下一層。
    樹裡沒有環，每個節點只會從它的父節點被放進佇列一次，所以不需要另外標記「已發現」。

時間複雜度：O(n)；空間複雜度：O(n)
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
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        result = []
        queue = deque([root])
        while queue:
            level = []
            for _ in range(len(queue)):     # 現在佇列裡的，剛好是這一層的全部節點
                node = queue.popleft()
                level.append(node.val)
                if node.left is not None:
                    queue.append(node.left)
                if node.right is not None:
                    queue.append(node.right)
            result.append(level)
        return result


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """依照 LeetCode 的層序格式（例如 [1, 2, None, 3]，沒有節點的位置寫 None）建出二元樹，回傳根節點。"""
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
    """把二元樹轉回 LeetCode 的層序格式（_build_tree 的反方向），最後面多餘的 None 會去掉。"""
    values = []
    queue = deque([root])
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


def _brute_force(root: Optional[TreeNode]) -> List[List[int]]:
    """不用佇列的做法：用堆疊做深度優先走訪（先左後右），把每個節點的值放進它那一層的串列。"""
    levels = []
    stack = [(root, 0)] if root is not None else []
    while stack:
        node, depth = stack.pop()
        if depth == len(levels):
            levels.append([])
        levels[depth].append(node.val)
        # 先放右邊再放左邊，這樣左邊會先被拿出來，同一層裡就會是由左到右
        if node.right is not None:
            stack.append((node.right, depth + 1))
        if node.left is not None:
            stack.append((node.left, depth + 1))
    return levels


def _random_tree(rng: random.Random, n: int) -> Optional[TreeNode]:
    """隨機長出一棵有 n 個節點的樹：每個新節點隨機接到某個還有空位的節點下面。"""
    if n == 0:
        return None
    root = TreeNode(rng.randint(-9, 9))
    open_slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = open_slots.pop(rng.randrange(len(open_slots)))
        child = TreeNode(rng.randint(-9, 9))
        setattr(parent, side, child)
        open_slots.append((child, "left"))
        open_slots.append((child, "right"))
    return root


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.levelOrder(None) == []                                           # 空樹
    assert sol.levelOrder(_build_tree([42])) == [[42]]                          # 只有根節點
    assert sol.levelOrder(_build_tree([1, 2, 3, 4, 5, 6, 7])) == [[1], [2, 3], [4, 5, 6, 7]]
    assert sol.levelOrder(_build_tree([1, 2, 3, None, 4, 5])) == [[1], [2, 3], [4, 5]]
    assert sol.levelOrder(_build_tree([1, 2, None, 3, None, 4])) == [[1], [2], [3], [4]]  # 一路往左
    assert sol.levelOrder(_build_tree([1, None, 2, None, 3])) == [[1], [2], [3]]          # 一路往右
    assert sol.levelOrder(_build_tree([0, -1, -1, 5, 5])) == [[0], [-1, -1], [5, 5]]      # 有重複的值

    # 2. 測試小幫手本身：建樹再轉回來，應該要一模一樣
    for values in ([1, 2, 3, None, 4, 5], [1, None, 2, None, 3], [5, 4, None, 3]):
        assert _to_values(_build_tree(values)) == values

    # 3. 隨機測試：和用堆疊做的深度優先走訪比對
    rng = random.Random(102)
    for _ in range(300):
        root = _random_tree(rng, rng.randint(0, 40))
        assert sol.levelOrder(root) == _brute_force(root)
        # 順便確認：轉成層序格式再建回來，答案也一樣
        assert sol.levelOrder(_build_tree(_to_values(root))) == _brute_force(root)

    # 4. 很深的樹（一路往左 5000 層）：迴圈寫法不怕遞迴上限
    root = TreeNode(0)
    node = root
    for v in range(1, 5000):
        node.left = TreeNode(v)
        node = node.left
    assert sol.levelOrder(root) == [[v] for v in range(5000)]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
