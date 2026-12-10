"""
Small helpers for testing LeetCode solutions on your own machine: linked lists and binary trees
Lesson: https://algorithm.sectools.tw/en/practice/templates/

When to use this:
    LeetCode functions often take a ListNode or TreeNode, but the test cases on the website are
    written as lists like [1, 2, null, 3]. To test on your own computer, use the functions here to
    turn a list into a linked list or binary tree, then turn the result back into a list to compare.
    LeetCode already defines ListNode and TreeNode for you, so when you submit, paste only class Solution.

Complexity (time / space; n is the number of nodes):
    build_list / list_values    O(n)    O(n)
    build_tree / tree_values    O(n)    O(n)
    tree_lines / print_tree     O(n)    O(n)

Usage: root = build_tree([3, 9, 20, None, None, 15, 7]); print_tree(root)
"""
from collections import deque
from typing import List, Optional


# ------------------------------------------------------------
# 1. Node classes (the same ones LeetCode provides; don't paste them when you submit)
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
# 2. Linked list <-> Python list
# ------------------------------------------------------------
def build_list(values: List[int]) -> Optional[ListNode]:
    """Turns [1, 2, 3] into 1 -> 2 -> 3 and returns the first node; an empty list returns None."""
    dummy = ListNode()              # a fake head node, so the first real node needs no special case
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def list_values(head: Optional[ListNode], limit: int = 10 ** 6) -> List[int]:
    """Turns 1 -> 2 -> 3 back into [1, 2, 3].

    limit is a safety net: if a bug links the list into a loop, you won't be stuck forever.
    """
    out = []
    while head is not None:
        if len(out) >= limit:
            raise ValueError("The linked list is too long; it may loop back on itself")
        out.append(head.val)
        head = head.next
    return out


# ------------------------------------------------------------
# 3. Binary tree <-> LeetCode's level-order format (None means no node in that spot)
# ------------------------------------------------------------
def build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Goes level by level, giving each node in the queue a left child and then a right child.

    An empty spot can't have children, so its children are never written into the list
    (this is different from the 2i+1, 2i+2 numbering of a complete binary tree).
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
    """Turns a binary tree back into LeetCode's level-order list, dropping extra None values at the end."""
    out = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)        # record the empty spot too, but it has no children
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def tree_lines(root: Optional[TreeNode]) -> List[str]:
    """Draws the tree lying on its side: root on the far left, right subtree above, left subtree below.

    It uses a loop, so even very deep trees are fine.
    """
    lines, stack = [], []
    node, depth, mark = root, 0, ""
    while stack or node is not None:
        while node is not None:     # go right as far as you can first: the right subtree is drawn on top
            stack.append((node, depth, mark))
            node, depth, mark = node.right, depth + 1, "┌─ "
        node, depth, mark = stack.pop()
        lines.append("    " * depth + mark + str(node.val))
        node, depth, mark = node.left, depth + 1, "└─ "
    return lines


def print_tree(root: Optional[TreeNode]) -> None:
    print("\n".join(tree_lines(root)) if root else "(empty tree)")


# ------------------------------------------------------------
# 4. Testing class Solution on your own machine
# ------------------------------------------------------------
# Paste your whole class Solution from LeetCode here (the two problems below are examples).
# Build the input with build_list / build_tree, turn the output back into a list with
# list_values / tree_values, and compare. For example:
#     assert list_values(Solution().reverseList(build_list([1, 2, 3]))) == [3, 2, 1]
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        while head is not None:
            nxt = head.next
            head.next = prev        # flip the arrow around
            prev, head = head, nxt
        return prev

    def maxDepth(self, root: Optional[TreeNode]) -> int:
        depth = 0
        level = [root] if root else []
        while level:                # go down one level at a time and count how many levels there are
            depth += 1
            level = [child for node in level for child in (node.left, node.right) if child]
        return depth


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _self_test() -> None:
    sol = Solution()
    # Linked lists: round trips, reversing, the empty list
    assert list_values(build_list([1, 2, 3])) == [1, 2, 3] and build_list([]) is None
    assert list_values(sol.reverseList(build_list([1, 2, 3]))) == [3, 2, 1]

    # Binary trees: LeetCode-style test cases
    root = build_tree([3, 9, 20, None, None, 15, 7])
    assert tree_values(root) == [3, 9, 20, None, None, 15, 7] and sol.maxDepth(root) == 3
    assert tree_lines(root) == ["        ┌─ 7", "    ┌─ 20", "        └─ 15", "3", "    └─ 9"]
    skew = build_tree([1, None, 2, 3])          # children of an empty spot never appear in the list
    assert skew.left is None and skew.right.left.val == 3
    assert build_tree([]) is None and tree_values(None) == [] and sol.maxDepth(None) == 0

    # Random tests: grow a random tree, turn it into a list and back; the shape and values must match
    rng = random.Random(104)
    for _ in range(300):
        root = TreeNode(rng.randint(-9, 9))
        nodes, depth = [root], {root: 1}        # depth also records which level each node is on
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
    print("All tests passed ✓")
