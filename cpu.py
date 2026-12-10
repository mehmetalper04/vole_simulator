import float8

STEP_LIMIT = 1000

OUTPUT_MODES = {0: "hex", 1: "signed", 2: "char", 3: "float"}


def signed(value):
    return value - 256 if value >= 128 else value


def char_text(value):
    if 32 <= value < 127:
        return chr(value)
    return "\\x%02X" % value


def format_output(value, mode):
    if mode == 0:
        return "%02X" % value
    if mode == 1:
        return str(signed(value))
    if mode == 2:
        return char_text(value)
    return float8.to_text(value)


def disassemble(ir):
    op = (ir >> 12) & 0xF
    r = (ir >> 8) & 0xF
    s = (ir >> 4) & 0xF
    t = ir & 0xF
    xy = ir & 0xFF
    if op == 0x1:
        return "LOAD R%X <- [%02X]" % (r, xy)
    if op == 0x2:
        return "LOAD R%X <- %02X" % (r, xy)
    if op == 0x3:
        return "STORE [%02X] <- R%X" % (xy, r)
    if op == 0x4:
        return "MOVE R%X <- R%X" % (t, s)
    if op == 0x5:
        return "ADD R%X <- R%X + R%X" % (r, s, t)
    if op == 0x6:
        return "FADD R%X <- R%X + R%X" % (r, s, t)
    if op == 0x7:
        return "OR R%X <- R%X | R%X" % (r, s, t)
    if op == 0x8:
        return "AND R%X <- R%X & R%X" % (r, s, t)
    if op == 0x9:
        return "XOR R%X <- R%X ^ R%X" % (r, s, t)
    if op == 0xA:
        return "ROT R%X right %d" % (r, t)
    if op == 0xB:
        if r == 0:
            return "JUMP %02X" % xy
        return "JUMP %02X if R%X == R0" % (xy, r)
    if op == 0xC:
        return "HALT"
    if op == 0xD:
        return "LOAD R%X <- [R%X]" % (r, t)
    if op == 0xE:
        return "STORE [R%X] <- R%X" % (t, r)
    if op == 0xF:
        if t in OUTPUT_MODES:
            return "OUT R%X as %s" % (r, OUTPUT_MODES[t])
        return "INVALID"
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
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        xy = ir & 0xFF
        regs = self.registers

        if op == 0x1:
            return self.set_register(r, self.memory.read(xy))
        if op == 0x2:
            return self.set_register(r, xy)
        if op == 0x3:
            self.memory.write(xy, regs[r])
            return "[%02X]=%02X" % (xy, regs[r])
        if op == 0x4:
            return self.set_register(t, regs[s])
        if op == 0x5:
            total = regs[s] + regs[t]
            result = total & 0xFF
            overflow = signed(regs[s]) + signed(regs[t]) != signed(result)
            effect = self.set_register(r, result)
            return effect + " (overflow)" if overflow else effect
        if op == 0x6:
            try:
                result = float8.add(regs[s], regs[t])
            except float8.FloatOverflow:
                self.stop("FLOAT OVERFLOW", address)
                return "FLOAT OVERFLOW"
            return self.set_register(r, result)
        if op == 0x7:
            return self.set_register(r, regs[s] | regs[t])
        if op == 0x8:
            return self.set_register(r, regs[s] & regs[t])
        if op == 0x9:
            return self.set_register(r, regs[s] ^ regs[t])
        if op == 0xA:
            amount = t % 8
            value = regs[r]
            rotated = ((value >> amount) | (value << (8 - amount))) & 0xFF
            return self.set_register(r, rotated)
        if op == 0xB:
            if regs[r] == regs[0]:
                self.pc = xy
                return "PC=%02X" % xy
            return "no jump"
        if op == 0xC:
            return self.stop("HALT", address)
        if op == 0xD:
            return self.set_register(r, self.memory.read(regs[t]))
        if op == 0xE:
            target = regs[t]
            self.memory.write(target, regs[r])
            return "[%02X]=%02X" % (target, regs[r])
        if op == 0xF and t in OUTPUT_MODES:
            text = format_output(regs[r], t)
            self.outputs.append(text)
            return "output: " + text
        return self.stop("INVALID INSTRUCTION", address)
