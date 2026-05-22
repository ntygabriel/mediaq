class Node:
    def __init__(self, track):
        self.track = track
        self.prev = None  # Anterior
        self.next = None  # Próximo


class DoublyLinkedList:
    def __init__(self):
        self.head = None    # 1º da fila
        self.tail = None    # Último da fila
        self.cursor = None  # Tocando agora
        self._size = 0      # Total de músicas

    def add(self, track):
        new_node = Node(track)
        if self.tail is None:         # Se vazia, é 1º e último
            self.head = new_node
            self.tail = new_node
            self.cursor = new_node    # inicia ocmo primeiro no cursor
        else:                         # Entra no final
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def remove_at(self, pos):
        node = self._get_node(pos)
        if node is None:
            raise IndexError("Posição inválida")

        if self.cursor is node:       # Move cursor se for apagado
            self.cursor = node.next or node.prev  # Se não tiver próximo vai para o anterior

        if node.prev:                 # Reconecta o de trás
            node.prev.next = node.next
        else:                         # Se não tem anterior, então ele era o primeiro e atualiza o primeiro
            self.head = node.next  

        if node.next:                 # Reconecta o da frente
            node.next.prev = node.prev
        else:                         # Ou atualiza o último
            self.tail = node.prev  

        self._size -= 1

    def current(self): # Música atual
        if self.cursor is None:
            return None
        return self.cursor.track

    def move_next(self): # Avança
        if self.cursor and self.cursor.next:
            self.cursor = self.cursor.next
            return True
        return False  

    def move_prev(self): # Volta
        if self.cursor and self.cursor.prev:
            self.cursor = self.cursor.prev
            return True
        return False  

    def reset_cursor(self): # Vai pro 1º
        self.cursor = self.head

    def _get_node(self, pos): # Caminha até a posição
        current = self.head
        for i in range(pos):
            if current is None:
                return None
            current = current.next
        return current

    def __len__(self): # Tamanho
        return self._size

    def __iter__(self): # Entrega 1 por vez pro loop (yield)
        current = self.head
        while current:
            yield current.track
            current = current.next