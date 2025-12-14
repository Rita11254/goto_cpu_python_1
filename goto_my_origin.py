# tobytes вместо tostring, тк устарело
# изменены типы и кол-во аргументов в _make_code

import dis
import struct
import array
import types
import functools
import sys


class _Bytecode:
    def __init__(self):
        code = (lambda: x if x else y).__code__.co_code
        opcode, oparg = struct.unpack_from('BB', code, 2)

        if dis.opname[opcode] == 'POP_JUMP_IF_FALSE':
            self.argument = struct.Struct('B')
            self.have_argument = 0
            self.jump_unit = 8 // oparg
        else:
            self.argument = struct.Struct('<H')
            self.have_argument = dis.HAVE_ARGUMENT
            self.jump_unit = 1

    @property
    def argument_bits(self):
        return self.argument.size * 8


_BYTECODE = _Bytecode()


def _make_code(code, codestring):
    attrs = {
        'co_argcount': code.co_argcount,
        'co_posonlyargcount': getattr(code, 'co_posonlyargcount', 0),
        'co_kwonlyargcount': code.co_kwonlyargcount,
        'co_nlocals': code.co_nlocals,
        'co_stacksize': code.co_stacksize,
        'co_flags': code.co_flags,
        'co_consts': code.co_consts,
        'co_names': code.co_names,
        'co_varnames': code.co_varnames,
        'co_filename': code.co_filename,
        'co_name': code.co_name,
        'co_qualname': getattr(code, 'co_qualname', code.co_name),
        'co_firstlineno': code.co_firstlineno,
        'co_linetable': getattr(code, 'co_linetable', getattr(code, 'co_lnotab', b'')),
        'co_exceptiontable': getattr(code, 'co_exceptiontable', b''),
        'co_freevars': code.co_freevars,
        'co_cellvars': code.co_cellvars,
    }
    if sys.version_info >= (3, 11):
        return types.CodeType(
            attrs['co_argcount'],
            attrs['co_posonlyargcount'],
            attrs['co_kwonlyargcount'],
            attrs['co_nlocals'],
            attrs['co_stacksize'],
            attrs['co_flags'],
            codestring,
            attrs['co_consts'],
            attrs['co_names'],
            attrs['co_varnames'],
            attrs['co_filename'],
            attrs['co_name'],
            attrs['co_qualname'],
            attrs['co_firstlineno'],
            attrs['co_linetable'],
            attrs['co_exceptiontable'],
            attrs['co_freevars'],
            attrs['co_cellvars']
        )


def _parse_instructions(code):
    extended_arg = 0
    extended_arg_offset = None
    pos = 0

    while pos < len(code):
        offset = pos
        if extended_arg_offset is not None:
            offset = extended_arg_offset

        opcode = struct.unpack_from('B', code, pos)[0]
        pos += 1

        oparg = None
        if opcode >= _BYTECODE.have_argument:
            if pos + _BYTECODE.argument.size > len(code):
                break
            oparg = extended_arg | _BYTECODE.argument.unpack_from(code, pos)[0]
            pos += _BYTECODE.argument.size

            if opcode == dis.EXTENDED_ARG:
                extended_arg = oparg << _BYTECODE.argument_bits
                extended_arg_offset = offset
                continue

        extended_arg = 0
        extended_arg_offset = None
        yield (dis.opname[opcode], oparg, offset)


def _write_instruction(buf, pos, opname, oparg=0):
    extended_arg = oparg >> _BYTECODE.argument_bits
    if extended_arg != 0:
        pos = _write_instruction(buf, pos, 'EXTENDED_ARG', extended_arg)
        oparg &= (1 << _BYTECODE.argument_bits) - 1

    opcode = dis.opmap[opname]
    buf[pos] = opcode
    pos += 1

    if opcode >= _BYTECODE.have_argument:
        _BYTECODE.argument.pack_into(buf, pos, oparg)
        pos += _BYTECODE.argument.size

    return pos


def _find_labels_and_gotos(code):
    labels = {}
    gotos = []

    block_stack = []
    block_counter = 0

    opname1 = oparg1 = offset1 = None
    opname2 = oparg2 = offset2 = None
    opname3 = oparg3 = offset3 = None

    for opname4, oparg4, offset4 in _parse_instructions(code.co_code):
        if opname1 in ('LOAD_GLOBAL', 'LOAD_NAME'):
            if opname2 == 'LOAD_ATTR' and opname3 == 'POP_TOP':
                name = code.co_names[oparg1]
                if name == 'label':
                    label_name = code.co_names[oparg2]
                    labels[label_name] = (offset1,
                                         offset4,
                                         tuple(block_stack))
                elif name == 'goto':
                    label_name = code.co_names[oparg2]
                    gotos.append((offset1,
                                 offset4,
                                 label_name,
                                 tuple(block_stack)))
        elif opname1 in ('SETUP_LOOP',
                         'SETUP_EXCEPT', 'SETUP_FINALLY',
                         'SETUP_WITH', 'SETUP_ASYNC_WITH'):
            block_counter += 1
            block_stack.append(block_counter)
        elif opname1 == 'POP_BLOCK' and block_stack:
            block_stack.pop()

        opname1, oparg1, offset1 = opname2, oparg2, offset2
        opname2, oparg2, offset2 = opname3, oparg3, offset3
        opname3, oparg3, offset3 = opname4, oparg4, offset4

    return labels, gotos


def _inject_nop_sled(buf, pos, end):
    while pos < end:
        pos = _write_instruction(buf, pos, 'NOP')


def _patch_code(code):
    labels, gotos = _find_labels_and_gotos(code)
    buf = array.array('B', code.co_code)

    for pos, end, _ in labels.values():
        _inject_nop_sled(buf, pos, end)

    for pos, end, label_name, origin_stack in gotos:
        try:
            _, target, target_stack = labels[label_name]
        except KeyError:
            raise SyntaxError(f'Unknown label {label_name!r}')

        target_depth = len(target_stack)
        if origin_stack[:target_depth] != target_stack:
            raise SyntaxError('Jump into different block')

        failed = False
        try:
            for i in range(len(origin_stack) - target_depth):
                pos = _write_instruction(buf, pos, 'POP_BLOCK')
            pos = _write_instruction(buf, pos, 'JUMP_ABSOLUTE', target // _BYTECODE.jump_unit)
        except (IndexError, struct.error):
            failed = True

        if failed or pos > end:
            raise SyntaxError('Jump out of too many nested blocks')

        _inject_nop_sled(buf, pos, end)

    return _make_code(code, buf.tobytes())


def with_goto(func_or_code):
    if isinstance(func_or_code, types.CodeType):
        return _patch_code(func_or_code)

    return functools.update_wrapper(
        types.FunctionType(
            _patch_code(func_or_code.__code__),
            func_or_code.__globals__,
            func_or_code.__name__,
            func_or_code.__defaults__,
            func_or_code.__closure__,
        ),
        func_or_code
    )

__all__ = ['with_goto']
