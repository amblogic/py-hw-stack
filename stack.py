from typing import Any


class Stack:
    """Класс стека с принципом работы LIFO (Last In — First Out)."""

    def __init__(self) -> None:
        """Создаёт пустой стек."""
        self.items: list[Any] = []

    def is_empty(self) -> bool:
        """
        Проверка стека на пустоту.

        Returns:
            bool: True, если стек пуст, иначе False.
        """
        return len(self.items) == 0

    def push(self, item: Any) -> None:
        """
        Добавляет новый элемент на вершину стека

        Args:
            item (Any): Добавляемый элемент.
        """
        self.items.append(item)

    def pop(self) -> Any:
        """
        Удаляет верхний элемент стека.

        Returns:
            Any: Верхний элемент стека.
        """
        return self.items.pop()

    def peek(self) -> Any:
        """
        Возвращает верхний элемент стека, но не удаляет его.

        Returns:
            Any: Верхний элемент стека.
        """
        return self.items[-1]

    def size(self) -> int:
        """
        Возвращает количество элементов в стеке.

        Returns:
            int: Размер стека.
        """
        return len(self.items)
    
    
def is_balanced(input_str: str) -> str:
    """
    Проверяет сбалансированность скобок.

    Args:
        input_str (str): Строка со скобками.

    Returns:
        str: 'Сбалансированно' или 'Несбалансированно'.
    """
    # Проверка типа входных данных
    if not isinstance(input_str, str):
        raise TypeError('Аргумент input_str должен быть строкой')
    
    stack = Stack()

    for char in input_str:

        # Если скобка открывающая — кладём в стек
        if char in "([{":
            stack.push(char)

        else:
            # Если стек пуст — нет пары для закрывающей скобки
            if stack.is_empty():
                return "Несбалансированно"

            # возьмем последний добавленный элемент
            top_element = stack.pop()

            # Проверяем соответствие закрывающей скобки с последгним элементом
            if (
                (char == ")" and top_element != "(")
                or (char == "]" and top_element != "[")
                or (char == "}" and top_element != "{")
            ):
                return "Несбалансированно"

    if stack.is_empty():
        return "Сбалансированно"

    return "Несбалансированно"
