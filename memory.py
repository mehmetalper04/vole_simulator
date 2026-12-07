HEX_DIGITS = "0123456789ABCDEFabcdef"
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


def is_hex(text):
    return len(text) > 0 and all(ch in HEX_DIGITS for ch in text)


def parse_line(content, used):
    if ":" not in content:
        return None, "missing ':' in '%s'" % content
    address_text, value_text = content.split(":", 1)
    address_text = address_text.strip()
    value_text = value_text.strip()
    if not is_hex(address_text) or len(address_text) > 2:
        return None, "invalid address '%s'" % content
    if value_text == "":
        return None, "missing value in '%s'" % content
    if not is_hex(value_text):
        return None, "invalid hex value '%s'" % content
    if len(value_text) not in (2, 4):
        return None, "value must have 2 or 4 hex digits in '%s'" % content
    address = int(address_text, 16)
    data = [int(value_text[i:i + 2], 16) for i in range(0, len(value_text), 2)]
    if address + len(data) > MEMORY_SIZE:
        return None, "value does not fit in memory at %02X in '%s'" % (address, content)
    for offset in range(len(data)):
        if address + offset in used:
            return None, "cell %02X is already filled in '%s'" % (address + offset, content)
    return (address, data), None


def parse_program(lines):
    memory = Memory()
    errors = []
    used = set()
    for number, raw in enumerate(lines, start=1):
        content = raw.split(";", 1)[0].strip()
        if content == "":
            continue
        record, error = parse_line(content, used)
        if error is not None:
            errors.append("Line %d: %s" % (number, error))
            continue
        address, data = record
        for offset, value in enumerate(data):
            memory.write(address + offset, value)
            used.add(address + offset)
    memory.mark_loaded()
    return memory, errors


def load_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError as problem:
        return None, ["cannot read file '%s' (%s)" % (path, problem.strerror or problem)]
    return parse_program(lines)
