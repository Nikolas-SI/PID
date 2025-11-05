from common import *
import sys

verbose = False
print_details = False
float_tol = 1e-3

with open(r'C:\Users\user\code\pid\test\scpi_commands.tsv','r') as f:
    f.readline()
    commands = f.read()
responses = []
results = []
def req(var):
    device.write1(f'{var}?\n')
    val = device.readline1()
    if verbose:
        print(f'{var}? -> {repr(val)}')
    return val[:-1]

def wr(var, value):
    device.write1(f'{var} {value}\n')
    if verbose:
        print(f'{var} = {value}')
    time.sleep(0.1)

conv_funs = {
    'float': float,
    'hex':   lambda x : int(x,16),
    'int':   int,
}
commands_parsed = {}
commands_mem = {}
for s in commands.split('\n'):
    if not len(s):
        continue
    cmd, mode, type_, v1, v2 = s.split('\t')
    if cmd.startswith('MEM:'):
        commands_mem[cmd] = ( mode, type_, v1, v2 )
    else:
        commands_parsed[cmd] = ( mode, type_, v1, v2 )

conv_funs = {
    'float': float,
    'int':   int,
}

# 2.7.1. Включить питание устройства
# 2.7.2. Считать значения переменных из раздела “Сохранение конфигурации” таблицы 1
# ТЗ (Кроме “MEM:SAVE”,“MEM:RESTORE”).
# 2.7.3. Считать соответствующие им в памяти значения переменных, которые имеют
# значения по умолчанию, равные считанным в п 2.7.2 переменным (столбец 4
# таблицы 1 ТЗ)
# 2.7.4. Проверить, что значения переменных из п 2.7.3 равны соответствующим
# значениям “по умолчанию”, полученным в п 2.7.2
fail_count = 0
def compare_initialized_values():
    status = 'PASSED'
    results = []
    global fail_count
    vals = {}
    for cmd_nvmem, params in commands_mem.items():
        cmd_nvmem = cmd_nvmem.strip()
        cmd_mem = cmd_nvmem[4:]
        req_nvmem = req(cmd_nvmem)
        req_mem = req(cmd_mem)
        if req_mem != req_nvmem:
            result =  f'FAILED ({req_mem} != {req_nvmem})'
            fail_count += 1
            status ='FAILED'
        else:
            result = f'OK'
        results.append(f'  {cmd_mem:20} {result}')
        vals[cmd_mem] = (req_mem, req_nvmem)
    print(status)
    if print_details or status != 'PASSED':
        print('\n'.join(results))
    return vals,results,status
input("Power cycle device and press ENTER")
device.read_all()
sys.stdout.write('Checking initial values in memory ')
values_0,results,status = compare_initialized_values()


values_1 = {}
for cmd_nvmem, params in commands_mem.items():
    cmd_nvmem = cmd_nvmem.strip()
    cmd_mem = cmd_nvmem[4:]
    _, type_, v1, v2 = params
    cnv = conv_funs[type_]
    old_nvmem_value = values_0[cmd_mem][1]
    new_nvmem_value = v1 if abs(cnv(old_nvmem_value)- cnv(v1))>float_tol else v2
    wr(cmd_nvmem, new_nvmem_value)
    values_1[cmd_mem] = [None, new_nvmem_value]
    results.append(f"changed {cmd_nvmem:20}  '{old_nvmem_value:10}' -> '{new_nvmem_value:10}'")
if print_details:
    print('\n'.join(results))

sys.stdout.write('Checking values in flash mirror ')
status = 'PASSED'
results = []
for cmd_nvmem, params in commands_mem.items():
    cmd_nvmem = cmd_nvmem.strip()
    cmd_mem = cmd_nvmem[4:]
    req_nvmem = req(cmd_nvmem)
    cnv = conv_funs[params[1]]
    must_be_value = cnv(values_1[cmd_mem][1])
    try:
        req_nvmem = cnv(req_nvmem)
    except:
        print(device.read_all())
        req_nvmem = np.nan

    if abs(req_nvmem - must_be_value)>float_tol:
        result = f'FAILED {req_nvmem} != {must_be_value}'
        fail_count += 1
        status = 'FAILED'
    else:
        result = f'OK'
    results.append(f'  {cmd_mem:20} {result}')
print(status)
if print_details or status != 'PASSED':
    print('\n'.join(results))

print('Saving MEM:* values to FLASH')
wr('MEM:SAVE', 1)


sys.stdout.write('Checking that working values are not changed ')

status = 'PASSED'
results = []
for cmd_nvmem, params in commands_mem.items():
    cmd_nvmem = cmd_nvmem.strip()
    cmd_mem = cmd_nvmem[4:]
    req_mem = req(cmd_mem)
    must_be_value = values_0[cmd_mem][0]
    cnv = conv_funs[params[1]]
    if abs(cnv(req_mem) - cnv(must_be_value))>float_tol:
        result = f'FAILED {cnv(req_nvmem)} != {cnv(must_be_value)}'
        fail_count += 1
        status = 'FAILED'
    else:
        result = f'OK'
    values_1[cmd_mem][0] = req_mem
    results.append(f'  {cmd_mem:20} {result}')
print(status)
if print_details or status != 'PASSED':
    print('\n'.join(results))

print("Restoring values from FLASH")
wr("MEM:RESTORE",1)
sys.stdout.write("Checking that work values == MEM:* ")
values_0,results,status = compare_initialized_values()

input("Power cycle device and press ENTER")
device.read_all()

sys.stdout.write("Checking that work values == MEM:* ")
values_0,results,status = compare_initialized_values()
sys.stdout.write("Checking that work values were the same as written before ")
status = 'PASSED'
results = []
for k in values_0:
    if abs(float(values_0[k][1]) - float(values_1[k][1])) > float_tol:
        fail_count+=1
        status = 'FAILED'
        results.append(f'{k} FAILED ({(values_0[k][1])} != {(values_1[k][1])})')
    else:
        results.append(f'{k} OK')
print(status)
if print_details or status != 'PASSED':
    print('\n'.join(results))


if fail_count:
    print(f'TEST7 FAILED with {fail_count} failed checks')
else:
    print(f'TEST7 PASSED')
    # if req_mem != req_nvmem:
    #     result = f'FAILED {req_mem} != {req_nvmem}'
    #     fail_count += 1
    # else:
    #     result = f'OK'
    # print(f'{cmd_mem:20} {result}')
    # vals[cmd_mem] = (req_mem, req_nvmem)

# 2.7.5. Изменить значения всех переменных из п 2.7.2 на новые, отличающиеся от
# значений из п 2.7.2, находящиеся в диапазоне допустимых значений
# 2.7.6. Записать 1 в “MEM:SAVE”
# 2.7.7. Повторить п 2.7.3
# 2.7.8. Проверить, что полученные значения в п 2.7.7 равны значениям из п. 2.7.3
# 2.7.9. Записать 1 в “MEM:RESTORE”
# 2.7.10. Повторить п 2.7.3
# 2.7.11. Проверить, что полученные значения в п 2.7.10 равны соответствующим
# значениям из п. 2.7.5
# 2.7.12. Выключить/включить питание устройства
# 2.7.13. Повторить п 2.7.3
# 2.7.14. Проверить, что значения переменных из п 2.7.3 равны соответствующим
# значениям “по умолчанию”, записанным в п 2.7.5
# 2.7.15. Подключить осциллограф к выходу канала “A”
# 2.7.16. Проверить, что значение напряжения в В равно значению переменной “OUT:A”,
# считанной в пункте 2.7.13.
# 2.7.17. Повторить пп 2.7.15 для каналов “B”, “C”, “D”, “E”, “F”.