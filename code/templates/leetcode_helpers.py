"""
LeetCode 本機測試小工具：鏈結串列與二元樹
相關教學：https://algorithm.sectools.tw/practice/templates/

什麼時候用：
    LeetCode 的函式常收到 ListNode 或 TreeNode，但網頁上的測資寫成 [1, 2, null, 3] 這種串列。
    在自己的電腦上測試時，先用這裡的函式把串列變成鏈結串列或二元樹，跑完再轉回串列比對。
    ListNode、TreeNode 這兩個類別 LeetCode 已經幫你定義好了，提交時只要貼 class Solution。

複雜度（時間 / 空間，n 是節點數）：
    build_list / list_values    O(n)    O(n)
    build_tree / tree_values    O(n)    O(n)
    tree_lines / print_tree     O(n)    O(n)

用法：root = build_tree([3, 9, 20, None, None, 15, 7]); print_tree(root)
"""
from collections import deque
from typing import List, Optional


# ------------------------------------------------------------
# 1. 節點類別（和 LeetCode 提供的一樣，提交時不用貼）
# ------------------------------------------------------------
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ------------------------------------------------------------
# 2. 鏈結串列 <-> Python 串列
# ------------------------------------------------------------
def build_list(values: List[int]) -> Optional[ListNode]:
    """[1, 2, 3] 變成 1 -> 2 -> 3，回傳開頭的節點；空串列回傳 None。"""
    dummy = ListNode()              # 假的開頭節點，省去「第一個節點」的特別處理
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def list_values(head: Optional[ListNode], limit: int = 10 ** 6) -> List[int]:
    """1 -> 2 -> 3 變回 [1, 2, 3]。limit 是保險：程式寫錯、接成環的時候不會卡住。"""
    out = []
    while head is not None:
        if len(out) >= limit:
            raise ValueError("鏈結串列太長，可能接成環了")
        out.append(head.val)
        head = head.next
    return out


# ------------------------------------------------------------
# 3. 二元樹 <-> LeetCode 的層序表示（None 代表那個位置沒有節點）
# ------------------------------------------------------------
def build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """依照層序，輪流替佇列裡的每個節點配上左孩子、右孩子。

    空位不會再有孩子，所以它的孩子不會寫進串列裡（和完全二元樹的 2i+1、2i+2 編號不同）。
    """
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def tree_values(root: Optional[TreeNode]) -> List[Optional[int]]:
    """二元樹變回 LeetCode 的層序表示，並去掉結尾多餘的 None。"""
    out = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)        # 空位也要記下來，但它沒有孩子
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def tree_lines(root: Optional[TreeNode]) -> List[str]:
    """把樹「躺下來」畫：根在最左邊，右子樹在上、左子樹在下。用迴圈寫，樹再深也不怕。"""
    lines, stack = [], []
    node, depth, mark = root, 0, ""
    while stack or node is not None:
        while node is not None:     # 先一路往右走：右子樹要畫在上面
            stack.append((node, depth, mark))
            node, depth, mark = node.right, depth + 1, "┌─ "
        node, depth, mark = stack.pop()
        lines.append("    " * depth + mark + str(node.val))
        node, depth, mark = node.left, depth + 1, "└─ "
    return lines


def print_tree(root: Optional[TreeNode]) -> None:
    print("\n".join(tree_lines(root)) if root else "（空樹）")


# ------------------------------------------------------------
# 4. 在本機測試 class Solution
# ------------------------------------------------------------
# 把 LeetCode 上寫好的 class Solution 整段貼在這裡（下面兩題是示範），輸入用 build_list /
# build_tree 做出來，輸出用 list_values / tree_values 轉回串列再比對，例如：
#     assert list_values(Solution().reverseList(build_list([1, 2, 3]))) == [3, 2, 1]
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        while head is not None:
            nxt = head.next
            head.next = prev        # 把箭頭反過來
            prev, head = head, nxt
        return prev

    def maxDepth(self, root: Optional[TreeNode]) -> int:
        depth = 0
        level = [root] if root else []
        while level:                # 一層一層往下，數總共有幾層
            depth += 1
            level = [child for node in level for child in (node.left, node.right) if child]
        return depth


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _self_test() -> None:
    sol = Solution()
    # 鏈結串列：來回轉換、反轉、空串列
    assert list_values(build_list([1, 2, 3])) == [1, 2, 3] and build_list([]) is None
    assert list_values(sol.reverseList(build_list([1, 2, 3]))) == [3, 2, 1]

    # 二元樹：LeetCode 風格的測資
    root = build_tree([3, 9, 20, None, None, 15, 7])
    assert tree_values(root) == [3, 9, 20, None, None, 15, 7] and sol.maxDepth(root) == 3
    assert tree_lines(root) == ["        ┌─ 7", "    ┌─ 20", "        └─ 15", "3", "    └─ 9"]
    skew = build_tree([1, None, 2, 3])          # 空位的孩子不會出現在串列裡
    assert skew.left is None and skew.right.left.val == 3
    assert build_tree([]) is None and tree_values(None) == [] and sol.maxDepth(None) == 0

    # 隨機測試：隨機長出一棵樹，轉成串列再轉回來，形狀和值都要一樣
    rng = random.Random(104)
    for _ in range(300):
        root = TreeNode(rng.randint(-9, 9))
        nodes, depth = [root], {root: 1}        # depth 順便記下每個節點在第幾層
        for _ in range(rng.randint(0, 30)):
            parent, side = rng.choice(nodes), rng.choice(["left", "right"])
            if getattr(parent, side) is None:
                child = TreeNode(rng.randint(-9, 9))
                setattr(parent, side, child)
                nodes.append(child)
                depth[child] = depth[parent] + 1
        values = tree_values(root)
        again = build_tree(values)
        assert tree_values(again) == values and len(tree_lines(again)) == len(nodes)
        assert sol.maxDepth(again) == max(depth.values())
        nums = [rng.randint(-9, 9) for _ in range(rng.randint(0, 10))]
        assert list_values(sol.reverseList(build_list(nums))) == nums[::-1]


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
