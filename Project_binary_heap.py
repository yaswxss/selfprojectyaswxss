class MinHeap:
    def __init__(self):
        self.heap = []

    def push(self, item):
        self.heap.append(item)
        i = len(self.heap) - 1
        while i > 0:
            p = (i - 1) // 2
            if self.heap[p][0] <= self.heap[i][0]:
                break
            self.heap[p], self.heap[i] = self.heap[i], self.heap[p]
            i = p

    def pop(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        root = self.heap[0]
        self.heap[0] = self.heap.pop()
        i = 0
        n = len(self.heap)
        while 2 * i + 1 < n:
            c = 2 * i + 1
            if c + 1 < n and self.heap[c + 1][0] < self.heap[c][0]:
                c += 1
            if self.heap[i][0] <= self.heap[c][0]:
                break
            self.heap[i], self.heap[c] = self.heap[c], self.heap[i]
            i = c
        return root

    def __len__(self):
        return len(self.heap)