class Stack:
    def __init__(self):
        self.items = []

    def empty(self):
        return len(self.items) == 0

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.empty():
            raise IndexError("pop from empty stack")
        return self.items.pop()

    def peek(self):
        if self.empty():
            raise IndexError("peek from empty stack")
        return self.items[-1]

    def size(self):
        return len(self.items)


def is_balanced(symbols):
    """Проверка сбалансированности скобок в строке."""
    stack = Stack()
    pairs = {")": "(", "]": "[", "}": "{"}
    opening = set(pairs.values())

    for symbol in symbols:
        if symbol in opening:
            stack.push(symbol)
        elif symbol in pairs:
            if stack.empty() or stack.peek() != pairs[symbol]:
                return False
            stack.pop()

    return stack.empty()


if __name__ == "__main__":
    s = input()
    if is_balanced(s):
        print("Сбалансированно")
    else:
        print("Несбалансированно")
