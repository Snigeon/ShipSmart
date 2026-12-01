"""
core.py - THE ALGORITHM ENGINE  (CPSC 335 Final Project)

This is the file you complete. Every project option (GridRestore, ShipSmart,
BloodLink) uses these SAME functions, so the app works as soon as they do.

    Part 1  build_index                      hash table + duplicate check
    Part 2  merge_sort, lower_bound          divide & conquer sort, binary search
    Part 3  MinHeap                          priority queue
    Part 4  greedy_select                    greedy algorithm
    Part 5  dp_select                        dynamic programming (0/1 knapsack)
    Part 6  bfs_reachable, dijkstra, mst_kruskal   graph algorithms
    Part 7  kmp_search                       string matching
    Part 8  tour_brute_force, tour_heuristic an NP-hard problem (TSP)

RULES (checked by check_project.py):
  * Write the algorithms yourself. Inside this file do NOT use:
    sorted(), .sort(), heapq, bisect, str.find(), str.index(), str.count(), re.
  * dict, set, list, collections.deque and itertools.permutations ARE allowed.
  * Do not change any function name or its inputs/outputs. The app and the
    tests depend on them.

Delete each `raise NotImplementedError(...)` line when you write that function.
Run  python check_project.py  to see which parts pass.
"""

from collections import deque
from itertools import permutations
import time


# =====================================================================
# PART 1 - Hash table lookup                              (Weeks 2, 11)
# =====================================================================
def build_index(records, key):
    index, duplicates, reported = {}, [], set()
    for rec in records:
        k = rec[key]
        if k in index:
            if k not in reported:
                reported.add(k)
                duplicates.append(k)
        else:
            index[k] = rec
    return index, duplicates


# =====================================================================
# PART 2 - Merge sort and binary search                        (Week 4)
# =====================================================================
def merge_sort(items, key=lambda x: x):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            merged.append(right[j]); j += 1
        else:
            merged.append(left[i]); i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def lower_bound(sorted_items, target, key=lambda x: x):
    lo, hi = 0, len(sorted_items)
    while lo < hi:
        mid = (lo + hi) // 2
        if key(sorted_items[mid]) < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


# =====================================================================
# PART 3 - Priority queue (binary min-heap)                    (Week 11)
# =====================================================================
class MinHeap:
    """A binary min-heap of (priority, item) pairs stored in a Python list.

    The SMALLEST priority comes out first. Priorities may be numbers or tuples.
    When two priorities are equal, the item pushed FIRST comes out first.
    Hint: store entries as (priority, counter, item) and compare (priority, counter).

    For index i: parent = (i - 1) // 2, children = 2*i + 1 and 2*i + 2.
    """

    def __init__(self):
        self._a = []          # the heap array
        self._count = 0       # insertion counter for tie-breaking

    def __len__(self):
        return len(self._a)

    def push(self, priority, item):
        self._a.append((priority, self._count, item))
        self._count += 1
        i = len(self._a) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self._a[i][:2] < self._a[parent][:2]:
                self._a[i], self._a[parent] = self._a[parent], self._a[i]
                i = parent
            else:
                break

    def peek(self):
        if not self._a:
            raise IndexError("peek from an empty heap")
        priority, _counter, item = self._a[0]
        return priority, item

    def pop(self):
        if not self._a:
            raise IndexError("pop from an empty heap")

        priority, _counter, item = self._a[0]  # read the winner BEFORE removing anything
        last = self._a.pop()  # remove the last leaf

        if self._a:  # entries remain -> repair the root
            self._a[0] = last
            i = 0
            n = len(self._a)
            while True:
                left = 2 * i + 1
                right = 2 * i + 2
                smallest = i
                if left < n and self._a[left][:2] < self._a[smallest][:2]:
                    smallest = left
                if right < n and self._a[right][:2] < self._a[smallest][:2]:
                    smallest = right
                if smallest == i:
                    break
                self._a[i], self._a[smallest] = self._a[smallest], self._a[i]
                i = smallest

        return priority, item
# =====================================================================
# PART 4 - Greedy                                               (Week 5)
# =====================================================================
def greedy_select(items, capacity):
    """Greedy choice: best value per unit of weight first.

    items    : list of dicts {"id": ..., "weight": positive int, "value": number}
    capacity : int, the most total weight you may take

    1) order the items by value / weight, highest first (use YOUR merge_sort;
       equal ratios keep their original order)
    2) walk that order and take every item that still fits

    Return (chosen_ids, total_value, total_weight), chosen_ids in the order taken.
    Target: O(n log n).
    """
    ordered = merge_sort(
        items,
        key=lambda item: -(item["value"] / item["weight"])
    )

    chosen_ids = []
    total_value = 0
    total_weight = 0

    for item in ordered:
        if total_weight + item["weight"] <= capacity:
            chosen_ids.append(item["id"])
            total_value += item["value"]
            total_weight += item["weight"]

    return chosen_ids, total_value, total_weight


# =====================================================================
# PART 5 - Dynamic programming: 0/1 knapsack                (Weeks 6-7)
# =====================================================================
def dp_select(items, capacity):
    """Same input and output as greedy_select, but always the BEST total value.

    Table: best[i][c] = best value using only the first i items with capacity c
      best[0][c] = 0
      best[i][c] = best[i-1][c]                                  (skip item i)
                   or best[i-1][c - w] + v   if w <= c           (take item i)
    Then walk back from best[n][capacity] to find which items were taken.

    Return (chosen_ids, total_value, total_weight). chosen_ids in the same order
    as the items list. Target: O(n * capacity) time.
    """
    n = len(items)

    best = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        item = items[i - 1]

        weight = item["weight"]
        value = item["value"]

        for c in range(capacity + 1):
            best[i][c] = best[i - 1][c]  # skip: always a candidate
            if weight <= c:  # take: only if it fits
                take = best[i - 1][c - weight] + value
                if take > best[i][c]:
                    best[i][c] = take

    chosen_ids = []
    total_value = best[n][capacity]
    total_weight = 0
    c = capacity

    for i in range(n, 0, -1):
        if best[i][c] != best[i - 1][c]:
            item = items[i - 1]

            chosen_ids.append(item["id"])
            total_weight += item["weight"]
            c -= item["weight"]

    chosen_ids.reverse()

    return chosen_ids, total_value, total_weight


# =====================================================================
# PART 6 - Graphs                                           (Weeks 9-10)
# graph format: dict  node -> list of (neighbor, weight), undirected
# =====================================================================
def bfs_reachable(graph, start, blocked_edge=None):
    """Breadth-first search from start.

    blocked_edge : None, or a pair (u, v) that may NOT be used in either
                   direction (for example a broken line or a closed road).

    Return a dict  node -> number of hops from start  for every reachable node
    (start itself has 0). Use collections.deque as the queue. Target: O(V + E).
    """
    distances = {start: 0}

    queue = deque([start])

    while queue:
        current = queue.popleft()

        for neighbor, weight in graph.get(current, []):
            if blocked_edge is not None:
                if ((current, neighbor) == blocked_edge or
                    (neighbor, current) == blocked_edge):
                    continue

            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1

                queue.append(neighbor)

    return distances


def dijkstra(graph, start):
    """Shortest paths from start (all weights >= 0). Use YOUR MinHeap.

    Return (dist, prev)
      dist[node] : length of the shortest path from start
      prev[node] : the node just before it on that path (prev[start] = None)
    Only reachable nodes appear in dist and prev. Target: O((V + E) log V).
    """
    dist = {start: 0}

    prev = {start: None}

    heap = MinHeap()
    heap.push(0, start)

    while len(heap) > 0:
        current_dist, current = heap.pop()

        if current_dist > dist[current]:
            continue

        for neighbor, weight in graph.get(current, []):
            new_dist = current_dist + weight

            if neighbor not in dist or new_dist < dist[neighbor]:
                dist[neighbor] = new_dist

                prev[neighbor] = current

                heap.push(new_dist, neighbor)

    return dist, prev


def path_to(prev, target):
    """GIVEN (do not change). Rebuild the path start -> target from prev."""
    if target not in prev:
        return []
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    path.reverse()
    return path


def mst_kruskal(nodes, edges):
    """Minimum spanning tree with Kruskal's algorithm + union-find.

    nodes : list of node ids
    edges : list of (u, v, cost)

    Sort the edges by cost (YOUR merge_sort), then add each edge whose ends are
    in different components. Return (tree_edges, total_cost), tree_edges as
    (u, v, cost) in the order added. Target: O(E log E).
    """
    sorted_edges = merge_sort(edges, key=lambda edge: edge[2])

    parent = {}
    rank = {}

    for node in nodes:
        parent[node] = node
        rank[node] = 0

    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    def union(a, b):
        root_a = find(a)
        root_b = find(b)

        if root_a == root_b:
            return False

        if rank[root_a] < rank[root_b]:
            parent[root_a] = root_b

        elif rank[root_a] > rank[root_b]:
            parent[root_b] = root_a

        else:
            parent[root_b] = root_a
            rank[root_a] += 1

        return True

    tree_edges = []
    total_cost = 0

    for u, v, cost in sorted_edges:
        if union(u, v):
            tree_edges.append((u, v, cost))
            total_cost += cost

    return tree_edges, total_cost

# =====================================================================
# PART 7 - String matching                                     (Week 12)
# =====================================================================
def kmp_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []

    fail = [0] * m
    k = 0
    for i in range(1, m):
        while k > 0 and pattern[i] != pattern[k]:
            k = fail[k - 1]
        if pattern[i] == pattern[k]:
            k += 1
        fail[i] = k

    hits, q = [], 0
    for i in range(n):
        while q > 0 and text[i] != pattern[q]:
            q = fail[q - 1]
        if text[i] == pattern[q]:
            q += 1
        if q == m:
            hits.append(i - m + 1)
            q = fail[m - 1]
    return hits


# =====================================================================
# PART 8 - An NP-hard problem: the shortest tour (TSP)          (Week 14)
# dist format: dist[a][b] = travel cost from place a to place b
# =====================================================================
def tour_cost(order, dist):
    """GIVEN (do not change). Cost of order[0] -> ... -> order[-1] -> order[0]."""
    return sum(dist[order[i]][order[(i + 1) % len(order)]] for i in range(len(order)))


def tour_brute_force(start, stops, dist):
    """EXACT answer: try every order of the stops (itertools.permutations).

    Each tour begins at start, visits every stop once, and returns to start.
    Return (order, cost) where order is a list beginning with start
    (do not repeat start at the end). If stops is empty return ([start], 0).
    Target: O(n!) - only for about 9 stops or fewer.
    """
    if len(stops) == 0:
        return ([start], 0)

    best_order = None
    best_cost = float("inf")

    for order in permutations(stops):
        full_order = [start] + list(order)

        cost = tour_cost(full_order, dist)

        if cost < best_cost:
            best_cost = cost
            best_order = full_order

    return best_order, best_cost


def tour_heuristic(start, stops, dist):
    """FAST answer: nearest neighbor, then 2-opt improvement.

    1) nearest neighbor: from start, always go to the closest unvisited stop
    2) 2-opt: try reversing every segment order[i..j] (i >= 1, so start stays
       first); keep a reversal if it makes the tour shorter; repeat until no
       reversal helps
    Return (order, cost) in the same format as tour_brute_force.
    """
    if len(stops) == 0:
        return ([start], 0)

    order = [start]
    unvisited = list(stops)
    current = start

    while unvisited:
        next_stop = min(
            unvisited,
            key=lambda stop: dist[current][stop]
        )

        order.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    improved = True

    while improved:
        improved = False

        for i in range(1, len(order) - 1):
            for j in range(i + 1, len(order)):
                new_order = order[:]
                new_order[i:j + 1] = reversed(new_order[i:j + 1])

                if tour_cost(new_order, dist) < tour_cost(order, dist):
                    order = new_order
                    improved = True

    cost = tour_cost(order, dist)
    return order, cost


# =====================================================================
# GIVEN - timing helper for the speed report               (Weeks 3, 13)
# =====================================================================
def time_it(func, *args, repeat=3):
    """GIVEN (do not change). Best wall-clock time in seconds over `repeat` runs."""
    best = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        func(*args)
        t = time.perf_counter() - t0
        best = t if best is None or t < best else best
    return best
