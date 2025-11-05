from common import *
verbose = False
float_eps = 1e-4
import time
with open(r'C:\Users\user\code\pid\test\scpi_commands.tsv','r') as f:
    f.readline()
    commands = f.read()
responses = []
results = []

conv_funs = {
    'float': float,
    'hex':   lambda x : int(x,16),
    'int':   int,
}
for s in commands.split('\n'):
    if not len(s):
        continue
    cmd, mode, type_, v1, v2 = s.split('\t')
    if mode == 'W':
        continue
    cmd = cmd.strip()
    device.write1(f'{cmd}?\n')
    response = device.readline1()

    if response == '\n' or len(response) == 0:
        print(f'{cmd + "?":20}? | NO_RESPONSE')
        result = 'NO RESPONSE'
        results.append(result)
        continue
    else:
        result = 'OK'
    print(f'{cmd + "?":20}? | {repr(response)}')
    responses.append(response)
    if mode != 'RW':
        continue
    type_ = type_.strip()
    if type_ not in conv_funs:
        print(f'type {type_} unsupported')
        continue
    conv = conv_funs[type_]
    result = ''
    for v in [v1, v2]:
        v = v.strip()
        if type_ == 'float':
            device.write1(f'{cmd} {conv(v):.5f}\n')
        else:
            device.write1(f'{cmd} {v}\n')
        #device.readline1()
        time.sleep(0.01)
        device.write1(f'{cmd}?\n')
        response = device.readline1().strip()
        comm = f'Wrote {repr(v)}, Read {repr(response)}'
        if response == '\n' or len(response) == 0:
            result += f'NO RESPONSE ({comm})\n'
            continue
        elif np.abs(conv(v) - conv(response)) > float_eps:
            result += f'FAILED, AS {v} != {response}, err = {conv(v) - conv(response)} ({comm})\n'
        else:
            result += f'OK ({comm})\n'
    if len(result) == 0:
        result = 'OK'
    print(result + '\n-------')
    results.append(result)

device.close()