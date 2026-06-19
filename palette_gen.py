#!/usr/bin/env python3
"""
palette-gen: Generate harmonious color palettes from any seed color.

Supports complementary, analogous, triadic, split-complementary,
tetradic, and monochromatic harmonies with CSS/Tailwind/JSON/SVG export.
"""

import argparse
import colorsys
import json
import math
import random
import sys
from typing import List, Tuple, Optional


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color string to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    return (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert RGB tuple to hex color string."""
    return f"#{r:02x}{g:02x}{b:02x}"


def rgb_to_hsl(r: int, g: int, b: int) -> Tuple[float, float, float]:
    """Convert RGB to HSL (h: 0-360, s: 0-1, l: 0-1)."""
    r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
    h, l, s = colorsys.rgb_to_hls(r_norm, g_norm, b_norm)
    return h * 360, s, l


def hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    """Convert HSL to RGB. h: 0-360, s: 0-1, l: 0-1."""
    h_norm = (h % 360) / 360.0
    r, g, b = colorsys.hls_to_rgb(h_norm, l, s)
    return (round(r * 255), round(g * 255), round(b * 255))


def hex_to_hsl(hex_color: str) -> Tuple[float, float, float]:
    """Convert hex to HSL."""
    r, g, b = hex_to_rgb(hex_color)
    return rgb_to_hsl(r, g, b)


def hsl_to_hex(h: float, s: float, l: float) -> str:
    """Convert HSL to hex."""
    r, g, b = hsl_to_rgb(h, s, l)
    return rgb_to_hex(r, g, b)


def clamp(value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Clamp a value between min and max."""
    return max(min_val, min(max_val, value))


def generate_complementary(h: float, s: float, l: float) -> List[str]:
    """Generate complementary palette (2 colors)."""
    return [
        hsl_to_hex(h, s, l),
        hsl_to_hex(h + 180, s, l),
    ]


def generate_analogous(h: float, s: float, l: float) -> List[str]:
    """Generate analogous palette (3 colors, 30° apart)."""
    return [
        hsl_to_hex(h - 30, s, l),
        hsl_to_hex(h, s, l),
        hsl_to_hex(h + 30, s, l),
    ]


def generate_triadic(h: float, s: float, l: float) -> List[str]:
    """Generate triadic palette (3 colors, 120° apart)."""
    return [
        hsl_to_hex(h, s, l),
        hsl_to_hex(h + 120, s, l),
        hsl_to_hex(h + 240, s, l),
    ]


def generate_split_complementary(h: float, s: float, l: float) -> List[str]:
    """Generate split-complementary palette (3 colors)."""
    return [
        hsl_to_hex(h, s, l),
        hsl_to_hex(h + 150, s, l),
        hsl_to_hex(h + 210, s, l),
    ]


def generate_tetradic(h: float, s: float, l: float) -> List[str]:
    """Generate tetradic (rectangular) palette (4 colors)."""
    return [
        hsl_to_hex(h, s, l),
        hsl_to_hex(h + 60, s, l),
        hsl_to_hex(h + 180, s, l),
        hsl_to_hex(h + 240, s, l),
    ]


def generate_monochromatic(
    h: float, s: float, l: float, count: int = 6
) -> List[str]:
    """Generate monochromatic palette with varied lightness."""
    colors = []
    l_step = 0.7 / max(count - 1, 1)
    start_l = max(0.15, l - 0.35)
    for i in range(count):
        new_l = clamp(start_l + i * l_step)
        colors.append(hsl_to_hex(h, s, new_l))
    return colors


def generate_shades(
    h: float, s: float, l: float, count: int = 5
) -> List[str]:
    """Generate lighter and darker shades of a color."""
    colors = []
    step = 0.4 / max(count - 1, 1)
    start_l = max(0.1, l - 0.2)
    for i in range(count):
        new_l = clamp(start_l + i * step)
        colors.append(hsl_to_hex(h, s, new_l))
    return colors


HARMONY_FUNCTIONS = {
    "complementary": generate_complementary,
    "analogous": generate_analogous,
    "triadic": generate_triadic,
    "split-complementary": generate_split_complementary,
    "tetradic": generate_tetradic,
    "mono": generate_monochromatic,
    "shades": generate_shades,
}


def random_hex() -> str:
    """Generate a random hex color."""
    return rgb_to_hex(
        random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)
    )


def ansi_color_block(hex_color: str) -> str:
    """Create an ANSI colored block for terminal display."""
    r, g, b = hex_to_rgb(hex_color)
    return f"\033[48;2;{r};{g};{b}m      \033[0m"


def ansi_text_color(hex_color: str) -> str:
    """Create ANSI colored text for terminal display."""
    r, g, b = hex_to_rgb(hex_color)
    return f"\033[38;2;{r};{g};{b}m"


def luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance for contrast checking."""
    vals = []
    for c in (r, g, b):
        c_norm = c / 255.0
        c_lin = c_norm / 12.92 if c_norm <= 0.03928 else ((c_norm + 0.055) / 1.055) ** 2.4
        vals.append(c_lin)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculate WCAG contrast ratio between two colors."""
    l1 = luminance(*hex_to_rgb(hex1))
    l2 = luminance(*hex_to_rgb(hex2))
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def text_color_for_bg(hex_bg: str) -> str:
    """Return black or white text color for readability on given background."""
    l = luminance(*hex_to_rgb(hex_bg))
    return "#000000" if l > 0.179 else "#ffffff"


def print_palette_terminal(name: str, colors: List[str], show_info: bool = True):
    """Print a palette with ANSI color blocks in the terminal."""
    print(f"\n  {'─' * 50}")
    print(f"  {name}")
    print(f"  {'─' * 50}")

    # Color blocks row
    blocks = "  "
    for color in colors:
        blocks += ansi_color_block(color) + " "
    print(blocks)

    # Hex values
    hex_row = "  "
    for color in colors:
        hex_row += f"{color:^8s}"
    print(hex_row)

    if show_info:
        # HSL values
        hsl_row = "  "
        for color in colors:
            h, s, l = hex_to_hsl(color)
            hsl_row += f"H:{h:3.0f}    "
        print(hsl_row)

        # Contrast with white and black
        for color in colors:
            cr_white = contrast_ratio(color, "#ffffff")
            cr_black = contrast_ratio(color, "#000000")
            best = "white" if cr_white > cr_black else "black"
            wcag = "AAA" if max(cr_white, cr_black) >= 7 else "AA" if max(cr_white, cr_black) >= 4.5 else "A"
            print(f"  {color} → contrast: {max(cr_white, cr_black):.1f}:1 ({wcag}) — use {best} text")


def export_css(palettes: dict) -> str:
    """Export palettes as CSS custom properties."""
    lines = [":root {"]
    for name, colors in palettes.items():
        lines.append(f"  /* {name} */")
        for i, color in enumerate(colors):
            var_name = f"--palette-{name.lower().replace(' ', '-')}-{i + 1}"
            lines.append(f"  {var_name}: {color};")
    lines.append("}")
    return "\n".join(lines)


def export_tailwind(palettes: dict) -> str:
    """Export palettes as Tailwind CSS config snippet."""
    colors_obj = {}
    for name, colors in palettes.items():
        key = name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        if len(colors) == 1:
            colors_obj[key] = colors[0]
        else:
            shades = {}
            for i, color in enumerate(colors):
                shade_num = (i + 1) * 100 // len(colors) * 10 or 50
                shades[str(shade_num)] = color
            colors_obj[key] = shades

    output = {
        "theme": {
            "extend": {
                "colors": colors_obj
            }
        }
    }
    return "// Add to your tailwind.config.js\nmodule.exports = " + json.dumps(output, indent=2) + ";"


def export_json(palettes: dict) -> str:
    """Export palettes as JSON."""
    data = {}
    for name, colors in palettes.items():
        data[name] = {
            "colors": colors,
            "hsl": [
                {"h": round(h, 1), "s": round(s, 3), "l": round(l, 3)}
                for h, s, l in (hex_to_hsl(c) for c in colors)
            ],
        }
    return json.dumps(data, indent=2)


def export_svg(palettes: dict, width: int = 800) -> str:
    """Export palettes as an SVG swatch card."""
    all_colors = []
    labels = []
    for name, colors in palettes.items():
        for i, color in enumerate(colors):
            all_colors.append(color)
            labels.append(f"{name} {i + 1}")

    n = len(all_colors)
    swatch_w = width // max(n, 1)
    swatch_h = 120
    label_h = 40
    total_h = swatch_h + label_h + 20

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total_h}" viewBox="0 0 {width} {total_h}">',
        f'<rect width="{width}" height="{total_h}" fill="#1a1a2e"/>',
    ]

    for i, (color, label) in enumerate(zip(all_colors, labels)):
        x = i * swatch_w
        text_color = text_color_for_bg(color)
        svg_parts.append(f'<rect x="{x}" y="10" width="{swatch_w}" height="{swatch_h}" fill="{color}" rx="4"/>')
        svg_parts.append(
            f'<text x="{x + swatch_w // 2}" y="{swatch_h + 30}" '
            f'fill="#cccccc" font-family="monospace" font-size="11" '
            f'text-anchor="middle">{color}</text>'
        )
        svg_parts.append(
            f'<text x="{x + swatch_w // 2}" y="{swatch_h + 45}" '
            f'fill="#888888" font-family="sans-serif" font-size="10" '
            f'text-anchor="middle">{label}</text>'
        )

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="palette-gen",
        description="🎨 Generate harmonious color palettes from any seed color.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  palette-gen "#3498db"                     # Complementary palette
  palette-gen "#e74c3c" --mode analogous    # Analogous palette
  palette-gen "#2ecc71" --mode triadic      # Triadic palette
  palette-gen --random                      # Random color palette
  palette-gen "#9b59b6" --export css        # Export as CSS variables
  palette-gen "#3498db" --mode mono --count 8  # 8 monochromatic shades
        """,
    )
    parser.add_argument(
        "color",
        nargs="?",
        default=None,
        help="Seed color in hex format (e.g., #3498db or 3498db)",
    )
    parser.add_argument(
        "--mode", "-m",
        choices=list(HARMONY_FUNCTIONS.keys()) + ["all"],
        default="complementary",
        help="Color harmony mode (default: complementary)",
    )
    parser.add_argument(
        "--count", "-c",
        type=int,
        default=6,
        help="Number of colors for mono/shades mode (default: 6)",
    )
    parser.add_argument(
        "--shades", "-s",
        type=int,
        default=0,
        help="Generate N lighter/darker shades (default: 0 = disabled)",
    )
    parser.add_argument(
        "--saturation",
        type=float,
        default=1.0,
        help="Saturation multiplier (default: 1.0)",
    )
    parser.add_argument(
        "--lightness",
        type=float,
        default=1.0,
        help="Lightness multiplier (default: 1.0)",
    )
    parser.add_argument(
        "--random", "-r",
        action="store_true",
        help="Generate from a random color",
    )
    parser.add_argument(
        "--export", "-e",
        choices=["css", "tailwind", "json", "svg"],
        default=None,
        help="Export format (prints to stdout or --output file)",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output file path (for --export)",
    )
    parser.add_argument(
        "--no-info",
        action="store_true",
        help="Hide HSL and contrast info in terminal output",
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="palette-gen 1.0.0",
    )
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    # Determine seed color
    if args.random:
        seed_hex = random_hex()
        print(f"  🎲 Random seed: {seed_hex}")
    elif args.color:
        seed_hex = args.color.lstrip("#")
        if len(seed_hex) == 3:
            seed_hex = "".join(c * 2 for c in seed_hex)
        seed_hex = "#" + seed_hex
    else:
        print("  Error: Provide a hex color or use --random")
        print("  Usage: palette-gen '#3498db' or palette-gen --random")
        sys.exit(1)

    # Validate hex
    try:
        hex_to_rgb(seed_hex)
    except ValueError:
        print(f"  Error: Invalid hex color '{seed_hex}'")
        sys.exit(1)

    # Convert to HSL
    h, s, l = hex_to_hsl(seed_hex)

    # Apply adjustments
    s = clamp(s * args.saturation)
    l = clamp(l * args.lightness)

    # Generate palettes
    palettes = {}

    if args.mode == "all":
        for mode_name, func in HARMONY_FUNCTIONS.items():
            if mode_name in ("mono", "shades"):
                palettes[mode_name.capitalize()] = func(h, s, l, args.count)
            else:
                palettes[mode_name.capitalize()] = func(h, s, l)
    else:
        func = HARMONY_FUNCTIONS[args.mode]
        if args.mode in ("mono", "shades"):
            palettes[args.mode.capitalize()] = func(h, s, l, args.count)
        else:
            palettes[args.mode.capitalize()] = func(h, s, l)

    # Add shades if requested
    if args.shades > 0 and args.mode not in ("shades", "mono"):
        palettes["Shades"] = generate_shades(h, s, l, args.shades)

    # Export or display
    if args.export:
        exporters = {
            "css": export_css,
            "tailwind": export_tailwind,
            "json": export_json,
            "svg": export_svg,
        }
        output = exporters[args.export](palettes)

        if args.output:
            with open(args.output, "w") as f:
                f.write(output)
            print(f"  ✅ Exported to {args.output}")
        else:
            print(output)
    else:
        print(f"\n  🎨 Palette Generator")
        print(f"  Seed: {seed_hex} (H:{h:.0f}° S:{s:.2f} L:{l:.2f})")
        for name, colors in palettes.items():
            print_palette_terminal(name, colors, show_info=not args.no_info)
        print()


if __name__ == "__main__":
    main()
