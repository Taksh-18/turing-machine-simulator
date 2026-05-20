BLANK = '_'


class TuringMachine:
    def __init__(self, input_string: str, pattern: str, replacement: str):
        if not pattern:
            raise ValueError("Pattern cannot be empty.")

        self.pattern = pattern
        self.replacement = replacement

        self.tape = list(BLANK + input_string + BLANK)
        self.head = 1
        self.state = 'q_scan'
        self.match_index = 0
        self.match_start = -1
        self.steps = []
        self.halted = False

    def step(self):
        if self.halted:
            return

        symbol = self._read()
        prev_state = self.state

        if self.state == 'q_scan':
            if symbol == BLANK:
                self._log(prev_state, symbol, 'q_reject', symbol, 'S')
                self.state = 'q_reject'
                self.halted = True
            elif symbol == self.pattern[0]:
                self.match_start = self.head
                self.match_index = 1
                next_state = 'q_replace' if len(self.pattern) == 1 else f'q_match_{self.match_index}'
                self._log(prev_state, symbol, next_state, symbol, 'R')
                self.state = next_state
                self.head += 1
            else:
                self._log(prev_state, symbol, 'q_scan', symbol, 'R')
                self.head += 1

        elif self.state.startswith('q_match_'):
            i = int(self.state.split('_')[-1])
            if symbol == self.pattern[i]:
                i += 1
                self.match_index = i
                if i == len(self.pattern):
                    self._log(prev_state, symbol, 'q_replace', symbol, 'S')
                    self.state = 'q_replace'
                else:
                    self.state = f'q_match_{i}'
                    self._log(prev_state, symbol, self.state, symbol, 'R')
                    self.head += 1
            else:
                self._log(prev_state, symbol, 'q_scan', symbol, 'S')
                self.state = 'q_scan'
                self.match_index = 0
                self.head = self.match_start + 1

        elif self.state == 'q_replace':
            pat_len = len(self.pattern)
            rep_len = len(self.replacement)
            start = self.match_start

            for j, ch in enumerate(self.replacement):
                if start + j < len(self.tape):
                    self.tape[start + j] = ch
                else:
                    self.tape.append(ch)

            if rep_len < pat_len:
                del self.tape[start + rep_len: start + pat_len]
            elif rep_len > pat_len:
                self.tape[start + pat_len: start + pat_len] = [BLANK] * (rep_len - pat_len)

            self._log(prev_state, f'"{self.pattern}"', 'q_scan', f'"{self.replacement}"', 'R')
            self.head = start + rep_len
            if self.head >= len(self.tape):
                self.tape.append(BLANK)
            self.state = 'q_scan'
            self.match_index = 0
            self.match_start = -1

    def run(self, max_steps=10000):
        while not self.halted and len(self.steps) < max_steps:
            self.step()
        if len(self.steps) >= max_steps:
            print("[WARNING] Max steps reached.")

    def get_output(self) -> str:
        return ''.join(self.tape).strip(BLANK)

    def _read(self):
        if self.head >= len(self.tape):
            self.tape.append(BLANK)
        return self.tape[self.head]

    def _log(self, from_state, read_sym, to_state, write_sym, direction):
        self.steps.append({
            'step':       len(self.steps) + 1,
            'from_state': from_state,
            'read':       read_sym,
            'write':      write_sym,
            'direction':  direction,
            'to_state':   to_state,
            'tape':       ''.join(self.tape).strip(BLANK) or BLANK,
            'head':       self.head,
        })


def print_trace(steps):
    header = f"{'Step':>5} {'From State':<14} {'Read':<14} {'Write':<14} {'Dir':<5} {'To State':<14} {'Tape'}"
    print(header)
    print('-' * len(header))
    for s in steps:
        print(f"{s['step']:>5} {s['from_state']:<14} {s['read']:<14} "
              f"{s['write']:<14} {s['direction']:<5} {s['to_state']:<14} {s['tape']}")


def run_example(input_str, pattern, replacement):
    print("=" * 60)
    print(f"  Input      : \"{input_str}\"")
    print(f"  Pattern    : \"{pattern}\"")
    print(f"  Replacement: \"{replacement}\"")
    print("=" * 60)
    tm = TuringMachine(input_str, pattern, replacement)
    tm.run()
    output = tm.get_output()
    print("\n── Execution Trace ──")
    print_trace(tm.steps)
    print(f"\nInput   : {input_str}")
    print(f"Output  : {output}")
    print(f"Result  : {'[REPLACED]' if output != input_str else '[NO MATCH]'}\n")


if __name__ == '__main__':
    run_example("abcabc", "ab", "XY")
    run_example("hello", "xyz", "ABC")
    run_example("aXb", "X", "123")
    run_example("a123b", "123", "X")
    run_example("aaaa", "aa", "B")

    print("=" * 60)
    print("  INTERACTIVE MODE")
    print("=" * 60)
    inp = input("Enter input string  : ")
    pat = input("Enter search pattern: ")
    rep = input("Enter replacement   : ")
    run_example(inp, pat, rep)
