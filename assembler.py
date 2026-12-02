from pathlib import Path
import shutil
import sys
from keycodes import keycodes

def key(key):
    if key.lower() in keycodes:
        return keycodes[key]
    else:
        return f"'{key}'"

def escape(string):
    string = string.replace('\\', '\\\\')
    return string.replace('"', '\\"')

script_directory = Path(__file__).resolve().parent
keyboard_layout = 'en_US'
print_delay = 10
key_delay = 50
combo_delay = 50

shutil.rmtree(fr'{script_directory}\code', ignore_errors=True)
Path(fr'{script_directory}\code').mkdir(exist_ok=True)
with open(fr'{script_directory}\script.txt', 'r') as script, open(fr'{script_directory}\code\code.ino', 'w') as output:
    output.write('#include <Keyboard.h>\n'
                 '#include <USB.h>\n'
                 'int usb_hid_poll_interval = 1;\n'
                 'void setup() {\n'
                f'\tKeyboard.begin(KeyboardLayout_{keyboard_layout});\n'
                 '\twhile (!USB.HIDReady()) {delay(1);}')
    line_index = 0
    for line in script:
        line_index += 1
        line = line.strip()
        in_comment = False
        new_line = ''
        for char in reversed(line):
            if char == ';':
                if not in_comment:
                    in_comment = True
                elif in_comment:
                    in_comment = None
                elif in_comment == None:
                    new_line += char
            else:
                if in_comment == None:
                    new_line += char
        line = new_line[::-1].strip()
        if line == '':
            pass
        else:
            args = line.partition(' ')[2]
            command = line.split()[0].lower()
            match command:
                case 'write' | 'print':
                    output.write(f'\n\tKeyboard.print("{escape(args)}");')
                case 'enter' | 'println' | 'writeln':
                    output.write(f'\n\tKeyboard.println("{escape(args)}");')
                case 'writeslow' | 'printslow':
                    output.write(f'\n\tKeyboard.printslow({print_delay}, "{escape(args)}");')
                case 'enterslow' | 'printslowln' | 'printlnslow' | 'writeslowln' | 'writelnslow':
                    output.write(f'\n\tKeyboard.printslowln({print_delay}, "{escape(args)}");')
                case 'key':
                    output.write(f'\n\tKeyboard.write({key(args)}, {key_delay});')
                case 'press':
                    output.write(f'\n\tKeyboard.press({key(args)});')
                case 'release':
                    output.write(f'\n\tKeyboard.release({key(args)});')
                case 'releaseall':
                    output.write('\n\tKeyboard.releaseAll();')
                case 'combo':
                    args = args.split()
                    for item in args:
                        output.write(f'\n\tKeyboard.press({key(item)});'
                                     f'\n\tdelay({combo_delay});')
                    output.write('\n\tKeyboard.releaseAll();')
                case 'delay':
                    output.write(f'\n\tdelay({args});')
                case 'rem' | 'reminder':
                    pass
                case _:
                    script.close()
                    output.close()
                    shutil.rmtree(fr'{script_directory}\code', ignore_errors=True)
                    print(f'Error on line {line_index}')
                    print(f'\t{line}')
                    print(f'\t{"^" * len(command)}')
                    print(f'Unknown command: {command}\n')
                    input('Press enter to exit')
                    sys.exit()
    output.write('\n} void loop() {}')
