STEP_LIMIT = 1000


def signed(value):
    return value - 256 if value >= 128 else value


def disassemble(ir):
    op = (ir >> 12) & 0xF
    r = (ir >> 8) & 0xF
    s = (ir >> 4) & 0xF
    xy = ir & 0xFF
    if op == 0x1:
        return "LOAD R%X <- [%02X]" % (r, xy)
    if op == 0x2:
        return "LOAD R%X <- %02X" % (r, xy)
    if op == 0x3:
        return "STORE [%02X] <- R%X" % (xy, r)
    return "INVALID"


class CPU:
    def __init__(self, memory, start=0):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = start & 0xFF
        self.ir = 0
        self.steps = 0
        self.outputs = []
        self.trace = []
        self.status = None
        self.stop_pc = None

    def set_register(self, index, value):
        self.registers[index] = value & 0xFF
        return "R%X=%02X" % (index, self.registers[index])

    def fetch(self):
        high = self.memory.read(self.pc)
        low = self.memory.read((self.pc + 1) & 0xFF)
        self.ir = (high << 8) | low
        self.pc = (self.pc + 2) & 0xFF

    def run(self, limit=STEP_LIMIT):
        while self.status is None:
            if self.steps >= limit:
                self.status = "STEP LIMIT REACHED"
                self.stop_pc = self.pc
                break
            address = self.pc
            self.fetch()
            self.steps += 1
            effect = self.execute(address)
            line = "%6d %02X %04X  %-22s %s" % (
                self.steps, address, self.ir, disassemble(self.ir), effect)
            self.trace.append(line.rstrip())
        return self.status

    def stop(self, status, address):
        self.status = status
        self.stop_pc = address
        return ""

    def execute(self, address):
        ir = self.ir
        op = (ir >> 12) & 0xF
        r = (ir >> 8) & 0xF
        xy = ir & 0xFF
        regs = self.registers

        if op == 0x1:
            return self.set_register(r, self.memory.read(xy))
        if op == 0x2:
            return self.set_register(r, xy)
        if op == 0x3:
            self.memory.write(xy, regs[r])
            return "[%02X]=%02X" % (xy, regs[r])
        return self.stop("INVALID INSTRUCTION", address)
