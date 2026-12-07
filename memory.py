MEMORY_SIZE = 256


class Memory:
    def __init__(self):
        self.cells = [0] * MEMORY_SIZE
        self.initial = [0] * MEMORY_SIZE

    def read(self, address):
        return self.cells[address & 0xFF]

    def write(self, address, value):
        self.cells[address & 0xFF] = value & 0xFF

    def mark_loaded(self):
        self.initial = list(self.cells)

    def changed_cells(self):
        return [(address, self.cells[address])
                for address in range(MEMORY_SIZE)
                if self.cells[address] != self.initial[address]]
