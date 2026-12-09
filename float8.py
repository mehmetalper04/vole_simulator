BIAS = 4
MIN_EXP = -4
MAX_EXP = 3


class FloatOverflow(Exception):
    pass


def decode(byte):
    sign = (byte >> 7) & 1
    exponent = ((byte >> 4) & 0b111) - BIAS
    mantissa = byte & 0b1111
    return sign, exponent, mantissa


def to_scaled(byte):
    sign, exponent, mantissa = decode(byte)
    magnitude = mantissa << (exponent + 4)
    return -magnitude if sign else magnitude


def from_scaled(value):
    if value == 0:
        return 0
    sign = 1 if value < 0 else 0
    magnitude = -value if value < 0 else value
    length = magnitude.bit_length()
    exponent = length - 8
    if exponent > MAX_EXP:
        raise FloatOverflow()
    if exponent < MIN_EXP:
        return 0
    mantissa = magnitude >> (length - 4)
    return (sign << 7) | ((exponent + BIAS) << 4) | mantissa


def add(a, b):
    return from_scaled(to_scaled(a) + to_scaled(b))


def to_text(byte):
    sign, exponent, mantissa = decode(byte)
    if mantissa == 0:
        return "0.0"
    value = mantissa / 16 * (2.0 ** exponent)
    return repr(-value if sign else value)
