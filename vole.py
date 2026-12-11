import sys

from cpu import CPU
from memory import is_hex, load_file

USAGE = "usage: python vole.py program.txt [--trace] [--start XY]"
TRACE_HEADER = "  STEP PC IR    INSTRUCTION            EFFECT"


def parse_arguments(args):
    path = None
    trace = False
    start = 0
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--trace":
            trace = True
        elif arg == "--start":
            if index + 1 >= len(args):
                return None, "missing value after --start"
            value = args[index + 1]
            if not is_hex(value) or len(value) > 2:
                return None, "invalid --start value '%s'" % value
            start = int(value, 16)
            index += 1
        elif arg.startswith("--"):
            return None, "unknown option '%s'" % arg
        elif path is None:
            path = arg
        else:
            return None, "too many program files"
        index += 1
    if path is None:
        return None, "missing program file"
    return (path, trace, start), None


def register_lines(registers):
    lines = []
    for row in (0, 8):
        cells = ["R%X=%02X" % (i, registers[i]) for i in range(row, row + 8)]
        lines.append("  " + " ".join(cells))
    return lines


def memory_line(memory):
    changed = memory.changed_cells()
    if not changed:
        return "  Changed memory: none"
    cells = ["[%02X]=%02X" % (address, value) for address, value in changed]
    return "  Changed memory: " + " ".join(cells)


def report(cpu, trace):
    lines = ["OUTPUT:"]
    if cpu.outputs:
        lines.extend("  " + text for text in cpu.outputs)
    else:
        lines.append("  (none)")
    if trace:
        lines.append("TRACE:")
        lines.append(TRACE_HEADER)
        lines.extend(cpu.trace)
    lines.append("FINAL STATE:")
    lines.append("  %s at PC=%02X after %d steps" % (cpu.status, cpu.stop_pc, cpu.steps))
    lines.extend(register_lines(cpu.registers))
    lines.append(memory_line(cpu.memory))
    return lines


def load_error_report(errors):
    lines = ["LOAD ERRORS:"]
    lines.extend("  " + error for error in errors)
    lines.append("%d error(s) found. Program not run." % len(errors))
    return lines


def main(args):
    options, problem = parse_arguments(args)
    if problem is not None:
        print("ERROR: " + problem)
        print(USAGE)
        return 2
    path, trace, start = options
    memory, errors = load_file(path)
    if memory is None:
        print("ERROR: " + errors[0])
        return 1
    if errors:
        print("\n".join(load_error_report(errors)))
        return 1
    cpu = CPU(memory, start)
    cpu.run()
    print("\n".join(report(cpu, trace)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as problem:
        print("ERROR: unexpected problem (%s)" % problem)
        sys.exit(1)
