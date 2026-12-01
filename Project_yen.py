import copy
from Project_binary_heap import MinHeap


def dijkstra(graph, source, target):
    dist = {source: 0}
    prev = {}
    heap = MinHeap()
    heap.push((0, source))

    while len(heap):
        d, u = heap.pop()
        if u == target:
            break
        if d > dist.get(u, float('inf')):
            continue
        for v, w in graph.get(u, {}).items():
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd
                prev[v] = u
                heap.push((nd, v))

    if target not in dist:
        return float('inf'), []

    path = []
    cur = target
    while cur != source:
        path.append(cur)
        cur = prev[cur]
    path.append(source)
    path.reverse()
    return dist[target], path


def yen_k_shortest(graph, source, target, K=3):
    first_dist, first_path = dijkstra(graph, source, target)
    if not first_path:
        return []

    A = [(first_dist, first_path)]
    B = MinHeap()

    for _ in range(1, K):
        prev_path = A[-1][1]
        for i in range(len(prev_path) - 1):
            spur = prev_path[i]
            root = prev_path[:i + 1]

            removed = []
            for _, p in A:
                if p[:i + 1] == root:
                    u, v = p[i], p[i + 1]
                    if v in graph.get(u, {}):
                        removed.append((u, v, graph[u][v]))
                        del graph[u][v]

            spur_dist, spur_path = dijkstra(graph, spur, target)
            if spur_path:
                total = root[:-1] + spur_path
                total_dist = sum(
                    graph[total[j]][total[j + 1]]
                    for j in range(len(total) - 1)
                )
                if not any(p == total for _, p in A):
                    B.push((total_dist, total))

            for u, v, w in removed:
                graph[u][v] = w

        if not len(B):
            break
        A.append(B.pop())

    return A