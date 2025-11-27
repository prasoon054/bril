import json
import sys
from collections import OrderedDict

terminator = ['br', 'jmp', 'ret']
def form_blocks(instrs):
    block = []
    for instr in instrs:
        if 'op' in instr: # labels don't have 'op'
            block.append(instr)
            if instr['op'] in terminator: # if encountered a terminator
                if len(block):
                    yield block
                block = []
        else: # if encountered a label
            if len(block):
                yield block
            block = [instr]
    if len(block):
        yield block

def block_map(basic_blocks):
    labelled_blocks = OrderedDict()
    for basic_block in basic_blocks:
        if 'label' in basic_block[0]:
            name = basic_block[0]['label']
            labelled_blocks[name] = basic_block[1:]
        else:
            name = f'block{len(labelled_blocks)}'
            labelled_blocks[name] = basic_block
    return labelled_blocks

def getcfg(labelled_blocks):
    cfg = {}
    for i, (name, block) in enumerate(labelled_blocks.items()):
        last = block[-1]
        if last['op']in ('jmp', 'br'):
            succ = last['labels']
        elif last['op']=='ret':
            succ = []
        else:
            if i < len(labelled_blocks)-1:
                succ = [list(labelled_blocks.keys())[i+1]]
            else:
                succ = []
        cfg[name] = succ
    return cfg

def mycfg():
    prog = json.load(sys.stdin)
    for func in prog['functions']:
        labelled_blocks = block_map(form_blocks(func['instrs']))
        cfg = getcfg(labelled_blocks)
        # print(cfg)
        print('digraph {} {{'.format(func['name']))
        for name in labelled_blocks:
            print(' {};'.format(name))
        for name, succ in cfg.items():
            print(' {} -> {};'.format(name, succ))
        print('}')

if __name__=='__main__':
    mycfg()
