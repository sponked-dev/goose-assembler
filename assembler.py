from pathlib import Path
import shutil
import sys
from keycodes import keycodes

def key(key):
    if key.lower() in keycodes:
        return keycodes[key]
    else:
        return f"'{key}'"

def string(string):
    string = string.replace('\\', '\\\\')
    return string.replace('"', '\\"')

script_directory = Path(__file__).resolve().parent
keyboard_layout = 'en_US'
print_delay = 10
key_delay = 50
combo_delay = 50
button_pin = 0

shutil.rmtree(fr'{script_directory}\code', ignore_errors=True)
Path(fr'{script_directory}\code').mkdir(exist_ok=True)
with open(fr'{script_directory}\script.txt', 'r') as script, open(fr'{script_directory}\code\code.ino', 'w') as output:
    for line in script:
        args = line.partition(' ')[2]
        command = line.split()[0].lower()
        match command:
            case 'layout':
                keyboard_layout = args
            case _:
                break
    output.write('#include <Keyboard.h>\n'
                 '#include <USB.h>\n'
                 'int usb_hid_poll_interval = 1;\n'
                 'void setup() {\n'
                f'\tKeyboard.begin(KeyboardLayout_{keyboard_layout});\n'
                f'\tpinMode({button_pin}, INPUT_PULLUP);\n'
                 '\twhile (!USB.HIDReady()) {delay(1);}')
    line_index = 0
    remblock = False
    tabs = 1
    for line in script:
        line_index += 1
        line = line.strip()
        if line == '':
            pass
        else:
            args = line.partition(' ')[2]
            command = line.split()[0].lower()
            if args.startswith('"'):
                args = args[1:args.rfind('"')]
            else:
                args = args.partition('//')[0].strip()
            if remblock:
                if command == 'endrem' or command == 'remend' or command == '*/':
                    remblock = False
            else:
                match command:
                    case 'write' | 'print' | 'type':
                        output.write(f'\n{"\t" * tabs}Keyboard.print("{string(args)}");')
                    case 'enter' | 'println' | 'writeln' | 'typeln':
                        output.write(f'\n{"\t" * tabs}Keyboard.println("{string(args)}");')
                    case 'writeslow' | 'printslow' | 'typeslow':
                        output.write(f'\n{"\t" * tabs}Keyboard.printslow({print_delay}, "{string(args)}");')
                    case 'enterslow' | 'printslowln' | 'printlnslow' | 'writeslowln' | 'writelnslow' | 'typeslowln' | 'typelnslow':
                        output.write(f'\n{"\t" * tabs}Keyboard.printslowln({print_delay}, "{string(args)}");')
                    case 'key':
                        output.write(f'\n{"\t" * tabs}Keyboard.write({key(args)}, {key_delay});')
                    case 'press':
                        output.write(f'\n{"\t" * tabs}Keyboard.press({key(args)});')
                    case 'release':
                        output.write(f'\n{"\t" * tabs}Keyboard.release({key(args)});')
                    case 'releaseall':
                        output.write(f'\n{"\t" * tabs}Keyboard.releaseAll();')
                    case 'combo':
                        args = args.split()
                        for item in args:
                            output.write(f'\n{"\t" * tabs}Keyboard.press({key(item)});'
                                            f'\n{"\t" * tabs}delay({combo_delay});')
                        output.write(f'\n{"\t" * tabs}Keyboard.releaseAll();')
                    case 'delay':
                        output.write(f'\n{"\t" * tabs}delay({args});')
                    case 'rem' | '//' | 'layout':
                        pass
                    case 'remblock' | '/*':
                        remblock = True
                    case 'repeat':
                        output.write(f'\n{"\t" * tabs}for (int i = 0; i < {args}; i++) {{')
                        tabs += 1
                    case 'endrepeat' | 'repeatend':
                        tabs -= 1
                        output.write(f'\n{"\t" * tabs}}}')
                    case 'waitforbutton':
                        output.write(f'\n{"\t" * tabs}while (digitalRead({button_pin})) {{delay(1);}}')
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
