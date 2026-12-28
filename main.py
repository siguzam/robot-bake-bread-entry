import struct
import zlib


class Canvas:
    def __init__(self, width, height, color=(255, 255, 255)):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for py in range(max(0, y), min(self.height, y + h)):
            for px in range(max(0, x), min(self.width, x + w)):
                self.set(px, py, color)

    def circle(self, cx, cy, radius, color):
        r2 = radius * radius
        for y in range(max(0, cy - radius), min(self.height, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(self.width, cx + radius + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(max(0, cy - ry), min(self.height, cy + ry + 1)):
            for x in range(max(0, cx - rx), min(self.width, cx + rx + 1)):
                if ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2 <= 1:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, thickness=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.circle(x0, y0, max(0, thickness // 2), color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def png_bytes(self):
        raw = b"".join(b"\x00" + bytes(self.pixels[y * self.width * 3:(y + 1) * self.width * 3])
                       for y in range(self.height))

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000",) * 7,
}


def draw_text(canvas, x, y, text, color, scale=1):
    for char in text.upper():
        bitmap = FONT.get(char, FONT[" "])
        for row, bits in enumerate(bitmap):
            for col, bit in enumerate(bits):
                if bit == "1":
                    canvas.rect(x + col * scale, y + row * scale, scale, scale, color)
        x += 6 * scale


def scene():
    c = Canvas(1024, 1024, (246, 226, 190))
    ink = (73, 54, 43)
    cream = (248, 231, 198)
    wood = (157, 91, 53)
    lightwood = (191, 126, 75)
    mint = (112, 190, 157)
    darkmint = (54, 129, 112)
    flour = (255, 250, 232)

    # Sunlit cream wall and warm morning glow
    c.rect(0, 0, 1024, 760, cream)
    c.ellipse(820, 170, 230, 190, (255, 239, 183))
    c.rect(0, 0, 1024, 760, cream)
    c.ellipse(800, 180, 210, 165, (250, 229, 184))

    # Window, bright panes, and simple rays
    c.rect(95, 90, 240, 245, ink)
    c.rect(108, 103, 214, 219, (157, 205, 211))
    c.rect(115, 110, 98, 98, (255, 236, 168))
    c.rect(217, 110, 98, 98, (193, 227, 218))
    c.rect(115, 212, 98, 102, (195, 225, 211))
    c.rect(217, 212, 98, 102, (255, 239, 184))
    c.rect(205, 103, 12, 219, ink)
    c.rect(108, 205, 214, 12, ink)
    c.rect(80, 326, 270, 18, wood)
    c.line(145, 110, 135, 160, (255, 249, 216), 5)
    c.line(278, 226, 290, 275, (255, 249, 216), 5)

    # Wall shelf and jars
    c.rect(605, 190, 320, 22, wood)
    c.rect(625, 212, 18, 62, ink)
    c.rect(887, 212, 18, 62, ink)
    for x, h, jarcolor in [(650, 77, (176, 201, 170)), (720, 92, (218, 171, 111)), (800, 72, (180, 197, 209)), (865, 86, (224, 192, 133))]:
        c.rect(x, 212 + 92 - h, 45, h, jarcolor)
        c.rect(x - 3, 212 + 92 - h - 10, 51, 13, ink)
        c.rect(x + 7, 212 + 92 - h + 9, 31, 5, (245, 231, 194))

    # Counter and front edge
    c.rect(0, 686, 1024, 338, wood)
    c.rect(0, 686, 1024, 28, (112, 64, 43))
    c.rect(0, 714, 1024, 310, lightwood)
    for y in (760, 850, 944):
        c.line(0, y, 1024, y, (146, 79, 49), 4)
    c.rect(76, 816, 190, 145, wood)
    c.circle(242, 886, 7, (236, 192, 121))

    # Flour trail and scattered puffs
    for x, y, r in [(120, 673, 16), (171, 657, 11), (218, 673, 15), (265, 650, 10), (305, 666, 13)]:
        c.ellipse(x, y, r + 12, r // 2 + 5, flour)
        c.circle(x, y, r, flour)
    for x, y, r in [(90, 625, 5), (330, 617, 7), (390, 672, 5), (740, 656, 7), (781, 669, 5)]:
        c.circle(x, y, r, flour)

    # Mixing bowl and wooden spoon
    c.ellipse(340, 785, 104, 62, ink)
    c.ellipse(340, 778, 94, 51, (176, 208, 207))
    c.ellipse(340, 765, 72, 27, (246, 239, 213))
    c.line(424, 739, 524, 678, ink, 13)
    c.ellipse(531, 674, 24, 12, ink)
    c.line(426, 736, 519, 679, (199, 145, 83), 7)
    c.ellipse(531, 674, 17, 7, (199, 145, 83))

    # Spilled flour sack at the left
    c.ellipse(118, 566, 62, 26, ink)
    c.rect(57, 566, 122, 91, (225, 204, 164))
    c.ellipse(118, 652, 62, 24, (213, 188, 145))
    c.line(64, 570, 172, 570, ink, 5)
    c.line(85, 580, 75, 620, (245, 234, 206), 4)
    c.ellipse(176, 659, 52, 18, flour)
    c.circle(194, 645, 8, flour)
    c.circle(218, 663, 7, flour)

    # Small cat watching from the right
    c.ellipse(883, 635, 60, 47, ink)
    c.ellipse(883, 636, 54, 41, (214, 142, 91))
    c.circle(848, 598, 31, ink)
    c.circle(918, 598, 31, ink)
    c.circle(883, 596, 46, ink)
    c.circle(883, 596, 40, (225, 157, 103))
    c.line(850, 563, 847, 531, ink, 12)
    c.line(847, 531, 870, 553, ink, 12)
    c.line(915, 563, 920, 531, ink, 12)
    c.line(920, 531, 896, 553, ink, 12)
    c.circle(867, 592, 5, ink)
    c.circle(899, 592, 5, ink)
    c.circle(883, 607, 5, (116, 68, 52))
    c.line(879, 614, 883, 618, ink, 3)
    c.line(883, 618, 888, 614, ink, 3)
    c.line(848, 609, 823, 603, ink, 2)
    c.line(848, 617, 823, 621, ink, 2)
    c.line(918, 609, 942, 603, ink, 2)
    c.line(918, 617, 942, 621, ink, 2)

    # Robot legs and feet
    c.line(468, 637, 458, 683, darkmint, 18)
    c.line(557, 637, 570, 683, darkmint, 18)
    c.ellipse(445, 687, 34, 16, ink)
    c.ellipse(578, 687, 34, 16, ink)
    c.ellipse(445, 685, 29, 11, mint)
    c.ellipse(578, 685, 29, 11, mint)

    # Arms reaching up to present the tray
    c.line(432, 501, 385, 548, darkmint, 24)
    c.circle(383, 550, 18, mint)
    c.line(593, 501, 642, 548, darkmint, 24)
    c.circle(645, 550, 18, mint)
    c.ellipse(512, 554, 143, 112, ink)
    c.ellipse(512, 548, 134, 104, mint)

    # Oversized apron hanging over the round belly
    c.rect(437, 511, 150, 137, (228, 181, 125))
    c.ellipse(512, 637, 75, 26, (209, 151, 99))
    c.line(446, 522, 425, 471, (228, 181, 125), 17)
    c.line(578, 522, 600, 471, (228, 181, 125), 17)
    c.line(462, 531, 562, 531, (247, 217, 175), 5)
    c.rect(483, 566, 58, 39, (215, 157, 103))
    c.line(512, 566, 512, 604, (247, 217, 175), 3)

    # Round head, ears, flour smudges, and antenna
    c.circle(512, 389, 121, ink)
    c.circle(512, 385, 113, mint)
    c.circle(397, 403, 20, darkmint)
    c.circle(627, 403, 20, darkmint)
    c.line(512, 279, 512, 235, ink, 10)
    c.circle(512, 222, 18, ink)
    c.circle(512, 222, 12, (255, 141, 103))
    c.circle(506, 218, 5, (255, 221, 155))
    # heart shaped lamp made from two lobes and a pointed base
    c.circle(494, 204, 10, (255, 150, 115))
    c.circle(510, 204, 10, (255, 150, 115))
    c.line(486, 207, 502, 224, (255, 150, 115), 8)
    c.line(518, 207, 502, 224, (255, 150, 115), 8)

    # Flour dust on crown and cheeks
    for x, y, r in [(437, 301, 13), (460, 284, 8), (483, 296, 11), (550, 286, 12), (574, 303, 8), (428, 419, 9), (597, 435, 10), (480, 453, 7)]:
        c.circle(x, y, r, flour)

    # Big friendly eyes and hopeful smile
    c.ellipse(475, 379, 17, 24, ink)
    c.ellipse(549, 379, 17, 24, ink)
    c.circle(480, 371, 5, (255, 255, 244))
    c.circle(554, 371, 5, (255, 255, 244))
    c.ellipse(512, 423, 24, 13, ink)
    c.ellipse(512, 418, 22, 11, mint)
    c.circle(462, 410, 10, (230, 147, 125))
    c.circle(562, 410, 10, (230, 147, 125))
    # Flour on arms and apron belly
    for x, y, r in [(399, 536, 9), (408, 548, 7), (615, 534, 8), (624, 548, 7), (461, 576, 9), (572, 594, 10), (496, 622, 8), (526, 615, 7)]:
        c.circle(x, y, r, flour)

    # Tray held proudly above the robot
    c.rect(339, 464, 348, 20, ink)
    c.rect(347, 455, 332, 14, (208, 141, 78))
    c.line(385, 547, 400, 474, darkmint, 10)
    c.line(642, 547, 627, 474, darkmint, 10)

    # Lopsided sourdough tower: leaning, bubbly and visibly overproofed
    c.ellipse(513, 448, 126, 18, (99, 60, 42))
    c.ellipse(508, 423, 114, 43, (153, 94, 56))
    c.ellipse(500, 391, 96, 54, (177, 111, 66))
    c.ellipse(485, 350, 78, 57, (191, 127, 77))
    c.ellipse(467, 312, 57, 48, (205, 145, 88))
    c.ellipse(460, 301, 44, 39, (216, 159, 99))
    c.ellipse(457, 292, 24, 14, (237, 198, 139))
    c.ellipse(497, 341, 21, 10, (230, 190, 128))
    c.ellipse(529, 395, 28, 12, (230, 190, 128))
    # Cracked face in the loaf
    c.line(446, 350, 460, 359, (95, 56, 40), 6)
    c.line(460, 359, 476, 354, (95, 56, 40), 6)
    c.circle(446, 339, 5, (82, 50, 38))
    c.circle(475, 339, 5, (82, 50, 38))
    c.line(447, 371, 460, 376, (95, 56, 40), 4)
    c.line(460, 376, 474, 368, (95, 56, 40), 4)
    # Flour dusting on loaf
    for x, y, r in [(430, 310, 6), (477, 298, 7), (510, 363, 6), (538, 414, 8), (465, 405, 6), (489, 431, 5)]:
        c.circle(x, y, r, (247, 225, 185))

    # A few cheerful flour motes in the air
    for x, y, r in [(300, 425, 5), (331, 394, 4), (689, 399, 5), (717, 438, 4), (359, 362, 3)]:
        c.circle(x, y, r, flour)
    return c


def main():
    import os

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.png")
    with open(output_path, "wb") as output:
        output.write(scene().png_bytes())


if __name__ == "__main__":
    main()
