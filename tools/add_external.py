"""Dopisuje listy zadań z LeetCode (głównie NeetCode 150) do module.yaml. Idempotentne."""
from pathlib import Path
import yaml

PREMIUM = "Premium na LeetCode; ta sama treść za darmo na neetcode.io (lista NeetCode 150)."
DATA = {
 "a01-zlozonosc-tablice": [("Concatenation of Array","concatenation-of-array","easy"),("Remove Element","remove-element","easy"),
   ("Remove Duplicates from Sorted Array","remove-duplicates-from-sorted-array","easy"),("Range Sum Query - Immutable","range-sum-query-immutable","easy"),
   ("Rotate Array","rotate-array","medium"),("Product of Array Except Self","product-of-array-except-self","medium")],
 "a02-hash-mapy": [("Contains Duplicate","contains-duplicate","easy"),("Two Sum","two-sum","easy"),("Valid Anagram","valid-anagram","easy"),
   ("Group Anagrams","group-anagrams","medium"),("Top K Frequent Elements","top-k-frequent-elements","medium"),
   ("Longest Consecutive Sequence","longest-consecutive-sequence","medium"),("Valid Sudoku","valid-sudoku","medium")],
 "a03-stringi": [("Longest Common Prefix","longest-common-prefix","easy"),("Is Subsequence","is-subsequence","easy"),
   ("Encode and Decode Strings","encode-and-decode-strings","medium",PREMIUM),("Palindromic Substrings","palindromic-substrings","medium"),
   ("Longest Palindromic Substring","longest-palindromic-substring","medium")],
 "a04-two-pointers": [("Valid Palindrome","valid-palindrome","easy"),("Two Sum II - Input Array Is Sorted","two-sum-ii-input-array-is-sorted","medium"),
   ("3Sum","3sum","medium"),("Container With Most Water","container-with-most-water","medium"),("Trapping Rain Water","trapping-rain-water","hard")],
 "a05-stos": [("Valid Parentheses","valid-parentheses","easy"),("Min Stack","min-stack","medium"),("Evaluate Reverse Polish Notation","evaluate-reverse-polish-notation","medium"),
   ("Daily Temperatures","daily-temperatures","medium"),("Car Fleet","car-fleet","medium"),("Largest Rectangle in Histogram","largest-rectangle-in-histogram","hard")],
 "a06-binary-search": [("Binary Search","binary-search","easy"),("Search a 2D Matrix","search-a-2d-matrix","medium"),("Koko Eating Bananas","koko-eating-bananas","medium"),
   ("Find Minimum in Rotated Sorted Array","find-minimum-in-rotated-sorted-array","medium"),("Search in Rotated Sorted Array","search-in-rotated-sorted-array","medium"),
   ("Time Based Key-Value Store","time-based-key-value-store","medium"),("Median of Two Sorted Arrays","median-of-two-sorted-arrays","hard")],
 "a07-sliding-window": [("Best Time to Buy and Sell Stock","best-time-to-buy-and-sell-stock","easy"),
   ("Longest Substring Without Repeating Characters","longest-substring-without-repeating-characters","medium"),
   ("Longest Repeating Character Replacement","longest-repeating-character-replacement","medium"),("Permutation in String","permutation-in-string","medium"),
   ("Minimum Window Substring","minimum-window-substring","hard"),("Sliding Window Maximum","sliding-window-maximum","hard")],
 "a08-linked-list": [("Reverse Linked List","reverse-linked-list","easy"),("Merge Two Sorted Lists","merge-two-sorted-lists","easy"),("Linked List Cycle","linked-list-cycle","easy"),
   ("Reorder List","reorder-list","medium"),("Remove Nth Node From End of List","remove-nth-node-from-end-of-list","medium"),
   ("Copy List with Random Pointer","copy-list-with-random-pointer","medium"),("Add Two Numbers","add-two-numbers","medium"),("LRU Cache","lru-cache","medium"),
   ("Merge k Sorted Lists","merge-k-sorted-lists","hard")],
 "a09-drzewa": [("Invert Binary Tree","invert-binary-tree","easy"),("Maximum Depth of Binary Tree","maximum-depth-of-binary-tree","easy"),
   ("Diameter of Binary Tree","diameter-of-binary-tree","easy"),("Same Tree","same-tree","easy"),("Subtree of Another Tree","subtree-of-another-tree","easy"),
   ("Lowest Common Ancestor of a Binary Search Tree","lowest-common-ancestor-of-a-binary-search-tree","medium"),
   ("Binary Tree Level Order Traversal","binary-tree-level-order-traversal","medium"),("Binary Tree Right Side View","binary-tree-right-side-view","medium"),
   ("Validate Binary Search Tree","validate-binary-search-tree","medium"),("Kth Smallest Element in a BST","kth-smallest-element-in-a-bst","medium"),
   ("Construct Binary Tree from Preorder and Inorder Traversal","construct-binary-tree-from-preorder-and-inorder-traversal","medium"),
   ("Binary Tree Maximum Path Sum","binary-tree-maximum-path-sum","hard")],
 "a10-heap": [("Kth Largest Element in a Stream","kth-largest-element-in-a-stream","easy"),("Last Stone Weight","last-stone-weight","easy"),
   ("K Closest Points to Origin","k-closest-points-to-origin","medium"),("Kth Largest Element in an Array","kth-largest-element-in-an-array","medium"),
   ("Task Scheduler","task-scheduler","medium"),("Find Median from Data Stream","find-median-from-data-stream","hard")],
 "a11-grafy": [("Number of Islands","number-of-islands","medium"),("Max Area of Island","max-area-of-island","medium"),("Clone Graph","clone-graph","medium"),
   ("Rotting Oranges","rotting-oranges","medium"),("Pacific Atlantic Water Flow","pacific-atlantic-water-flow","medium"),
   ("Course Schedule","course-schedule","medium"),("Course Schedule II","course-schedule-ii","medium"),("Graph Valid Tree","graph-valid-tree","medium",PREMIUM),
   ("Redundant Connection","redundant-connection","medium"),("Word Ladder","word-ladder","hard")],
 "a12-backtracking": [("Subsets","subsets","medium"),("Combination Sum","combination-sum","medium"),("Permutations","permutations","medium"),
   ("Subsets II","subsets-ii","medium"),("Combination Sum II","combination-sum-ii","medium"),("Word Search","word-search","medium"),
   ("Letter Combinations of a Phone Number","letter-combinations-of-a-phone-number","medium"),("N-Queens","n-queens","hard")],
}
root = Path(__file__).resolve().parents[1] / "content" / "algorithms"
for mid, items in DATA.items():
    p = root / mid / "module.yaml"
    d = yaml.safe_load(p.read_text())
    if d.get("external"):
        continue
    ext = []
    for it in items:
        e = {"title": it[0], "url": f"https://leetcode.com/problems/{it[1]}/", "site": "LeetCode", "difficulty": it[2]}
        if len(it) > 3:
            e["note"] = it[3]
        ext.append(e)
    with p.open("a") as f:
        f.write("# Po zaliczeniu zadań z modułu: te same wzorce na LeetCode (odhacz w aplikacji).\n")
        f.write(yaml.safe_dump({"external": ext}, allow_unicode=True, sort_keys=False, width=200))
    print("ok", mid, len(ext))
