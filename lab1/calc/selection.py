import random


def partition(values, left, right, rng):
    pivot_index = rng.randint(left, right)
    values[pivot_index], values[right] = values[right], values[pivot_index]
    pivot = values[right]
    i = left
    for j in range(left, right):
        if values[j] <= pivot:
            values[i], values[j] = values[j], values[i]
            i += 1
    values[i], values[right] = values[right], values[i]
    return i


def statistic(values, k, seed=None):
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= len(values):
        raise ValueError('номер статистики вне допустимого диапазона')
    rng = random.Random(seed)
    left, right = 0, len(values) - 1
    target = k - 1
    while left < right:
        index = partition(values, left, right, rng)
        if index == target:
            return values[index]
        if target < index:
            right = index - 1
        else:
            left = index + 1
    return values[left]
