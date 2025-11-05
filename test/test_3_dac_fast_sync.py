from common import *
import time
reqs = []
max_val = 2 ** 16 - 1
hexes_ = np.arange(0, max_val, 1000, dtype=int)
hexes_ = np.concatenate([hexes_, [max_val]])
for ch in 'ABCDEF':
    rand_ = np.random.random_integers(max_val, size=100)
    hexes = np.concatenate([hexes_, rand_])
    floats = []
    for i in hexes:
        s = f'{ch} {i:04X}\n'
        device.write1(s)
        #device.readline1()
        time.sleep(0.01)
        device.write1(f'OUT:{ch}?\n')
        r = device.readline1()
        floats.append(float(r))
        reqs.append((s.strip(), r.strip()))
    failed = np.abs(np.array(floats) / 2.5 - np.array(hexes) / (2 ** 16)) > (1 / 2 ** 16)
    if np.any(failed):
        print(f'TEST for channel {ch} FAILED')
        print(f'FAILED values ({np.sum(failed)}/{len(hexes)}) follows:')
        for a, b in np.array(reqs)[failed]:
            print(f'{a} -> {b}')
    else:
        print(f'TEST for channel {ch} OK')
