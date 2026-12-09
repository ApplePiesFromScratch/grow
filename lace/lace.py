"""LACE on the desk: a line-for-line port of lace.ino's ground_begin() and latch() (James Pugmire's sketch).

The glass is pc_frame: 1,024 bytes, 8,192 dots, dot (x, y) at byte ((y >> 3) << 7) + x, bit y & 7. Lit = a path laid
there; dark = below theta, a wall. Each latch: the forgetting carry clears dots at the odd stride 4099 (every dot once a
lap); each of 96 headings reads three dots 9 ahead (straight, and SA each side), turns away from dark, steps, and lays a
lit dot. Counters wrap at 16 bits, as on the board. No teacher, no target.

Options for the tests: wall=False makes reads() always open (the ablation); paused headings neither turn, step nor lay.
"""
NK, STRIDE, FD, RA, SA = 96, 4099, 1, 8, 4
STX = [8,8,8,8,7,7,7,6,6,5,4,4,3,2,2,1,0,-1,-2,-2,-3,-4,-4,-5,-6,-6,-7,-7,-7,-8,-8,-8,-8,-8,-8,-8,-7,-7,-7,-6,-6,-5,-4,-4,-3,-2,-2,-1,0,1,2,2,3,4,4,5,6,6,7,7,7,8,8,8]
STY = [0,1,2,2,3,4,4,5,6,6,7,7,7,8,8,8,8,8,8,8,7,7,7,6,6,5,4,4,3,2,2,1,0,-1,-2,-2,-3,-4,-4,-5,-6,-6,-7,-7,-7,-8,-8,-8,-8,-8,-8,-8,-7,-7,-7,-6,-6,-5,-4,-4,-3,-2,-2,-1]
SNX = [72,72,71,69,67,64,60,56,51,46,40,34,27,21,14,7,0,-7,-14,-21,-27,-34,-40,-46,-51,-56,-60,-64,-67,-69,-71,-72,-72,-72,-71,-69,-67,-64,-60,-56,-51,-46,-40,-34,-27,-21,-14,-7,0,7,14,21,27,34,40,46,51,56,60,64,67,69,71,72]
SNY = [0,7,14,21,27,34,40,46,51,56,60,64,67,69,71,72,72,72,71,69,67,64,60,56,51,46,40,34,27,21,14,7,0,-7,-14,-21,-27,-34,-40,-46,-51,-56,-60,-64,-67,-69,-71,-72,-72,-72,-71,-69,-67,-64,-60,-56,-51,-46,-40,-34,-27,-21,-14,-7]
BARFR = [4, 8, 12, 16, 24, 32, 48, 64]


class Lace:
    def __init__(self, scatter=0xACE1, bar=4, wall=True):
        self.scatter_state = scatter
        self.bar, self.wall = bar, wall
        self.frame = bytearray([0xFF] * 1024)
        self.laid = self.forgot = self.cursor = self.facc = 0
        self.paused = False
        self.kx, self.ky, self.kh = [0] * NK, [0] * NK, [0] * NK
        for n in range(NK):                      # three separate statements, as in the sketch
            self.kx[n] = self.scatter(0, 1024)
            self.ky[n] = self.scatter(0, 512)
            self.kh[n] = self.scatter(0, 64)

    def scatter(self, lo, hi):
        x = self.scatter_state
        x ^= (x << 7) & 0xFFFF
        x ^= x >> 9
        x ^= (x << 8) & 0xFFFF
        self.scatter_state = x
        return lo + x % (hi - lo)

    def lit(self, x, y):
        return (self.frame[((y >> 3) << 7) + x] >> (y & 7)) & 1

    def reads(self, x, y, h):
        """1: a wall ahead (dark). 0: open."""
        if not self.wall:
            return 0
        h &= 63
        px, py = (x + SNX[h]) & 1023, (y + SNY[h]) & 511
        return 1 - self.lit(px >> 3, py >> 3)

    def latch(self):
        self.facc = (self.facc + BARFR[self.bar]) & 0xFFFF
        while self.facc >= FD:
            self.facc -= FD
            x, y = self.cursor & 127, self.cursor >> 7
            i, m = ((y >> 3) << 7) + x, 1 << (y & 7)
            if self.frame[i] & m:
                self.frame[i] &= ~m & 0xFF
                self.forgot = (self.forgot + 1) & 0xFFFF
            self.cursor = (self.cursor + STRIDE) & 8191
        if self.paused:
            return
        for n in range(NK):
            x, y, h = self.kx[n], self.ky[n], self.kh[n]
            f, l, r = self.reads(x, y, h), self.reads(x, y, (h - SA) & 0xFF), self.reads(x, y, (h + SA) & 0xFF)
            if f <= l and f <= r:
                pass
            elif f > l and f > r:
                h = (h + (RA if self.scatter(0, 2) else -RA)) & 0xFF
            elif l < r:
                h = (h - RA) & 0xFF
            else:
                h = (h + RA) & 0xFF
            h &= 63
            x, y = (x + STX[h]) & 1023, (y + STY[h]) & 511
            self.kx[n], self.ky[n], self.kh[n] = x, y, h
            dx, dy = x >> 3, y >> 3                  # lay((uint8_t)(x >> 3), (uint8_t)(y >> 3), &laid)
            i, m = ((dy >> 3) << 7) + dx, 1 << (dy & 7)
            if not self.frame[i] & m:
                self.frame[i] |= m
                self.laid = (self.laid + 1) & 0xFFFF

    # ---- readings ----
    def lit_set(self):
        return {(x, y) for y in range(64) for x in range(128) if self.lit(x, y)}

    def popcount(self):
        return sum(bin(b).count("1") for b in self.frame)

    def coherence(self):
        """Among lit dots, the share of their 4 neighbours that are lit (wrapping), over the glass's lit share."""
        s = self.lit_set()
        if not s or len(s) == 8192:
            return None
        nb = sum(((x + dx) % 128, (y + dy) % 64) in s for x, y in s for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        from fractions import Fraction as Fr
        return Fr(nb, 4 * len(s)) / Fr(len(s), 8192)

    def state_text(self):
        heads = " ".join(f"{a},{b},{c}" for a, b, c in zip(self.kx, self.ky, self.kh))
        return (f"laid {self.laid} forgot {self.forgot} cursor {self.cursor} facc {self.facc} scatter {self.scatter_state}\n"
                f"heads {heads}\nglass {self.frame.hex()}\n")
