def _earlier(a, b, descending):
    return a > b if descending else a < b


def quick(values, descending=False):
    def order(left, right):
        while left < right:
            pivot = values[(left + right) // 2]
            i, j = left, right
            while i <= j:
                while _earlier(values[i], pivot, descending):
                    i += 1
                while _earlier(pivot, values[j], descending):
                    j -= 1
                if i <= j:
                    values[i], values[j] = values[j], values[i]
                    i += 1
                    j -= 1
            if j - left < right - i:
                order(left, j)
                left = i
            else:
                order(i, right)
                right = j
    order(0, len(values) - 1)


def merge(values, descending=False):
    def order(left, right):
        if left >= right:
            return
        middle = (left + right) // 2
        order(left, middle)
        order(middle + 1, right)
        result = []
        i, j = left, middle + 1
        while i <= middle and j <= right:
            if _earlier(values[j], values[i], descending):
                result.append(values[j])
                j += 1
            else:
                result.append(values[i])
                i += 1
        result.extend(values[i:middle + 1])
        result.extend(values[j:right + 1])
        values[left:right + 1] = result
    order(0, len(values) - 1)


def heap(values, descending=False):
    def sift(i, size):
        while True:
            chosen = i
            for child in (2 * i + 1, 2 * i + 2):
                if child < size and _earlier(values[chosen], values[child], descending):
                    chosen = child
            if chosen == i:
                return
            values[i], values[chosen] = values[chosen], values[i]
            i = chosen
    for i in range(len(values) // 2 - 1, -1, -1):
        sift(i, len(values))
    for end in range(len(values) - 1, 0, -1):
        values[0], values[end] = values[end], values[0]
        sift(0, end)
