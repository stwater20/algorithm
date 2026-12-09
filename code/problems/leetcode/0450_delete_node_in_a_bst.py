"""
LeetCode 450. Delete Node in a BST
題目連結：https://leetcode.com/problems/delete-node-in-a-bst/
用到的演算法：二元搜尋樹的刪除（三種情況＋用後繼接手）
網站教學：https://algorithm.sectools.tw/data-structures/binary-search-trees/

題目在問什麼（用我們自己的話）：
    給你一棵二元搜尋樹的根和一個值 key。如果樹裡有值等於 key 的節點，就把它刪掉，
    回傳刪除後的根（樹裡沒有 key 的話，原樣回傳）。刪除之後必須依然是一棵二元搜尋樹。

解題想法：
    先像搜尋一樣往下走，找到要刪除的節點 z，同時記住它的父親。接著分三種情況：
    1. z 沒有左孩子：讓 z 的右子樹接手 z 的位置。
    2. z 沒有右孩子：讓 z 的左子樹接手 z 的位置。
    3. z 左右都有孩子：找出右子樹裡最小的節點 y（z 的後繼），請 y 來接手。
       y 比左子樹的每個值都大，又比右子樹剩下的每個值都小，放在 z 的位置剛剛好；
       而且 y 一定沒有左孩子。如果 y 不是 z 的右孩子，先讓 y 的右子樹接手 y 原本的位置，
       再讓 y 接下 z 的右子樹；最後 y 接下 z 的左子樹，搬到 z 的位置。
    「讓某棵子樹接手某個位置」只要改父親的一個指標。我們把節點整個搬過去，而不是複製值，
    這樣每個值都還住在原本的節點裡。全部用迴圈完成，樹很深也不怕遞迴上限。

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
    def deleteNode(self, root: Optional[TreeNode], key: int) -> Optional[TreeNode]:
        # 1. 找到要刪除的節點 z，並記住它的父親
        parent, z = None, root
        while z is not None and z.val != key:
            parent = z
            z = z.left if key < z.val else z.right
        if z is None:
            return root                         # 樹裡沒有 key，什麼都不用做

        # 2. 算出「接手 z 位置」的那棵子樹 replacement
        if z.left is None:                      # 情況一：沒有左孩子
            replacement = z.right
        elif z.right is None:                   # 情況二：沒有右孩子
            replacement = z.left
        else:                                   # 情況三：左右都有孩子
            y_parent, y = z, z.right
            while y.left is not None:           # 右子樹裡一路往左走到底，就是後繼 y
                y_parent, y = y, y.left
            if y_parent is not z:               # y 不是 z 的右孩子
                y_parent.left = y.right         # y 的右子樹接手 y 原本的位置
                y.right = z.right               # y 接下 z 的右子樹
            y.left = z.left                     # y 接下 z 的左子樹
            replacement = y

        # 3. 讓 replacement 接手 z 在父親底下的位置
        if parent is None:
            return replacement                  # z 是根：replacement 成為新的根
        if parent.left is z:
            parent.left = replacement
        else:
            parent.right = replacement
        return root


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


def _nodes(root: Optional[TreeNode]) -> List[TreeNode]:
    out, todo = [], [root] if root is not None else []
    while todo:
        node = todo.pop()
        out.append(node)
        todo += [c for c in (node.left, node.right) if c is not None]
    return out


def _is_bst(root: Optional[TreeNode]) -> bool:
    """中序走訪嚴格遞增，就是合法的二元搜尋樹（題目保證值都不重複）。"""
    vals = _inorder(root)
    return all(a < b for a, b in zip(vals, vals[1:]))


def _check(root: Optional[TreeNode], key: int) -> None:
    before = _inorder(root)
    owner = {id(n): n.val for n in _nodes(root)}
    new_root = Solution().deleteNode(root, key)
    after = _inorder(new_root)
    assert after == [v for v in before if v != key], (before, key, after)   # 只少了 key
    assert _is_bst(new_root)
    assert all(owner[id(n)] == n.val for n in _nodes(new_root))             # 節點沒有被「換值」


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.deleteNode(None, 3) is None                              # 空樹
    assert sol.deleteNode(_build_tree([5]), 5) is None                  # 刪掉唯一的節點
    root = _build_tree([5, 3, 6])
    assert sol.deleteNode(root, 9) is root and _inorder(root) == [3, 5, 6]  # 不在樹裡：原樣回傳
    _check(_build_tree([5, 3, 6, 2, 4, None, 7]), 2)                    # 葉子
    _check(_build_tree([5, 3, 6, 2, 4, None, 7]), 6)                    # 沒有左孩子
    _check(_build_tree([5, 3, 6, 2]), 3)                                # 沒有右孩子
    _check(_build_tree([5, 3, 6, 2, 4, None, 7]), 3)                    # 兩個孩子，後繼剛好是右孩子
    _check(_build_tree([50, 30, 80, None, None, 60, 90, None, 70]), 50)  # 刪除根，後繼 60 在更深處、還有右孩子
    new_root = sol.deleteNode(_build_tree([50, 30, 80, None, None, 60, 90, None, 70]), 50)
    assert new_root.val == 60 and new_root.right.left.val == 70        # 70 接手了 60 原本的位置

    # 2. 隨機測試：隨機建樹、刪除隨機的值（有時候不在樹裡），檢查結果
    rng = random.Random(450)
    for _ in range(600):
        values = rng.sample(range(100), rng.randint(0, 30))
        root = None
        for v in values:
            root = _insert(root, v)
        key = rng.choice(values) if values and rng.random() < 0.85 else rng.randint(0, 99)
        _check(root, key)

    # 3. 連續刪除到樹變空
    values = rng.sample(range(1000), 200)
    root = None
    for v in values:
        root = _insert(root, v)
    for v in rng.sample(values, len(values)):
        root = sol.deleteNode(root, v)
        assert _is_bst(root)
    assert root is None

    # 4. 很深的樹（一路往右 20000 層）：迴圈寫法不怕遞迴上限
    root = TreeNode(0)
    node = root
    for v in range(1, 20000):
        node.right = TreeNode(v)
        node = node.right
    root = sol.deleteNode(root, 19999)
    root = sol.deleteNode(root, 0)
    assert root.val == 1

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
