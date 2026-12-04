"""Infill Sort, a stable sorting rule for consecutive arrivals that fit one gap."""


def infill_sort(records, *, key=lambda record: record):
    """Sort a list in place. Equal keys retain their original order."""
    first = 1
    while first < len(records):
        first_key = key(records[first])
        if not first_key < key(records[first - 1]):
            first += 1
            continue

        # The first late record determines one fixed gap in the ordered prefix.
        gap = first - 1
        while gap > 0 and first_key < key(records[gap - 1]):
            gap -= 1
        upper = key(records[gap])
        lower = key(records[gap - 1]) if gap else None

        end = first + 1
        previous = first_key
        ordered = True
        while end < len(records):
            candidate = key(records[end])
            if not candidate < upper or (gap > 0 and candidate < lower):
                break
            if candidate < previous:
                ordered = False
            previous = candidate
            end += 1

        group = records[first:end]
        if not ordered:
            group.sort(key=key)
        records[gap:end] = group + records[gap:first]
        first = end


if __name__ == "__main__":
    values = [2, 10, 13, 16, 19, 22, 25, 8, 4, 7, 3]
    print("Arrival order", values)
    infill_sort(values)
    print("Sorted order ", values)
