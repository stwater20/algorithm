"""
LeetCode を手元でテストするための小さな道具：連結リストと二分木
サイトの解説記事：https://algorithm.sectools.tw/ja/practice/templates/

どんなときに使うか：
    LeetCode の関数はよく ListNode や TreeNode を受け取りますが、Web ページ上のテストデータは
    [1, 2, null, 3] のようなリストで書かれています。自分のパソコンでテストするときは、まずここの関数で
    リストを連結リストや二分木に変換し、実行し終えたらリストに戻して比べましょう。
    ListNode と TreeNode の 2 つのクラスは LeetCode 側で定義済みなので、
    提出するときは class Solution だけを貼れば大丈夫です。

計算量（時間 / 空間。n はノード数）：
    build_list / list_values    O(n)    O(n)
    build_tree / tree_values    O(n)    O(n)
    tree_lines / print_tree     O(n)    O(n)

使い方：root = build_tree([3, 9, 20, None, None, 15, 7]); print_tree(root)
"""
from collections import deque
from typing import List, Optional


# ------------------------------------------------------------
# 1. ノードのクラス（LeetCode が用意しているものと同じなので、提出時に貼る必要はありません）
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
# 2. 連結リスト <-> Python のリスト
# ------------------------------------------------------------
def build_list(values: List[int]) -> Optional[ListNode]:
    """[1, 2, 3] を 1 -> 2 -> 3 にして、先頭のノードを返します。空のリストなら None を返します。"""
    dummy = ListNode()              # 仮の先頭ノード。「最初のノード」だけを特別扱いする手間が省けます
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def list_values(head: Optional[ListNode], limit: int = 10 ** 6) -> List[int]:
    """1 -> 2 -> 3 を [1, 2, 3] に戻します。

    limit は保険です。プログラムを間違えて輪につないでしまっても、無限ループになりません。
    """
    out = []
    while head is not None:
        if len(out) >= limit:
            raise ValueError("連結リストが長すぎます。輪になっているかもしれません")
        out.append(head.val)
        head = head.next
    return out


# ------------------------------------------------------------
# 3. 二分木 <-> LeetCode のレベル順の表し方（None はその位置にノードがないこと）
# ------------------------------------------------------------
def build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """レベル順に、キューの中の各ノードへ左の子、右の子を順番に割り当てていきます。

    空いた位置にはそれ以上子がないので、その子はリストに書かれません
    （完全二分木の 2i+1、2i+2 という番号づけとは違います）。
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
    """二分木を LeetCode のレベル順の表し方に戻し、末尾の余分な None を取り除きます。"""
    out = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)        # 空いた位置も記録しますが、その下に子はありません
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def tree_lines(root: Optional[TreeNode]) -> List[str]:
    """木を「横に寝かせて」描きます。根がいちばん左、右の部分木が上、左の部分木が下です。

    ループで書いてあるので、木がどれだけ深くても大丈夫です。
    """
    lines, stack = [], []
    node, depth, mark = root, 0, ""
    while stack or node is not None:
        while node is not None:     # まず右へ進めるだけ進みます：右の部分木を上に描くためです
            stack.append((node, depth, mark))
            node, depth, mark = node.right, depth + 1, "┌─ "
        node, depth, mark = stack.pop()
        lines.append("    " * depth + mark + str(node.val))
        node, depth, mark = node.left, depth + 1, "└─ "
    return lines


def print_tree(root: Optional[TreeNode]) -> None:
    print("\n".join(tree_lines(root)) if root else "（空の木）")


# ------------------------------------------------------------
# 4. class Solution を手元でテストする
# ------------------------------------------------------------
# LeetCode で書いた class Solution をここにまるごと貼りつけます（下の 2 問はお手本です）。入力は build_list /
# build_tree で作り、出力は list_values / tree_values でリストに戻してから比べます。たとえば：
#     assert list_values(Solution().reverseList(build_list([1, 2, 3]))) == [3, 2, 1]
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        while head is not None:
            nxt = head.next
            head.next = prev        # 矢印の向きを逆にします
            prev, head = head, nxt
        return prev

    def maxDepth(self, root: Optional[TreeNode]) -> int:
        depth = 0
        level = [root] if root else []
        while level:                # 1 層ずつ下へ進み、全部で何層あるかを数えます
            depth += 1
            level = [child for node in level for child in (node.left, node.right) if child]
        return depth


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _self_test() -> None:
    sol = Solution()
    # 連結リスト：行ったり来たりの変換、反転、空のリスト
    assert list_values(build_list([1, 2, 3])) == [1, 2, 3] and build_list([]) is None
    assert list_values(sol.reverseList(build_list([1, 2, 3]))) == [3, 2, 1]

    # 二分木：LeetCode 形式のテストデータ
    root = build_tree([3, 9, 20, None, None, 15, 7])
    assert tree_values(root) == [3, 9, 20, None, None, 15, 7] and sol.maxDepth(root) == 3
    assert tree_lines(root) == ["        ┌─ 7", "    ┌─ 20", "        └─ 15", "3", "    └─ 9"]
    skew = build_tree([1, None, 2, 3])          # 空いた位置の子はリストに現れません
    assert skew.left is None and skew.right.left.val == 3
    assert build_tree([]) is None and tree_values(None) == [] and sol.maxDepth(None) == 0

    # ランダムテスト：木をランダムに育て、リストに変換してから戻しても、形も値も同じであること
    rng = random.Random(104)
    for _ in range(300):
        root = TreeNode(rng.randint(-9, 9))
        nodes, depth = [root], {root: 1}        # depth には、ついでに各ノードが何層目にあるかを記録します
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
    print("すべてのテストに合格しました ✓")
