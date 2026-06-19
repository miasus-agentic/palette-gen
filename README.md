# 🎨 palette-gen

A Python CLI tool that generates harmonious color palettes from any seed color. Supports multiple color harmony algorithms and exports to CSS, Tailwind, JSON, and SVG formats.

## Features

- 🎯 Generate palettes from any hex color
- 🔄 Multiple harmony modes: complementary, analogous, triadic, split-complementary, tetradic, monochromatic
- 🌈 Terminal preview with ANSI color blocks
- 📦 Export to CSS variables, Tailwind config, JSON, SVG swatches
- 🎲 Random palette generation
- 🔧 Adjustable saturation and lightness variations
- 📋 Copy-friendly output

## Installation

```bash
pip install palette-gen
```

Or run directly:

```bash
git clone https://github.com/miasus-agentic/palette-gen.git
cd palette-gen
pip install -e .
```

## Usage

### Basic palette from a color

```bash
# Complementary palette (default)
palette-gen "#3498db"

# Analogous palette
palette-gen "#e74c3c" --mode analogous

# Triadic palette
palette-gen "#2ecc71" --mode triadic

# Monochromatic palette with 8 shades
palette-gen "#9b59b6" --mode mono --count 8
```

### All harmony modes

```bash
palette-gen "#3498db" --mode all
```

### Export formats

```bash
# CSS variables
palette-gen "#3498db" --export css

# Tailwind config
palette-gen "#3498db" --export tailwind

# JSON
palette-gen "#3498db" --export json

# SVG swatch card
palette-gen "#3498db" --export svg --output palette.svg
```

### Random palette

```bash
palette-gen --random
palette-gen --random --mode triadic
```

### Adjust variations

```bash
# Generate lighter/darker shades
palette-gen "#3498db" --shades 5

# Adjust saturation
palette-gen "#3498db" --saturation 1.2

# Adjust lightness
palette-gen "#3498db" --lightness 0.8
```

## Harmony Modes

| Mode | Description | Colors |
|------|-------------|--------|
| `complementary` | Opposite on color wheel | 2 |
| `analogous` | Adjacent colors | 3 |
| `triadic` | 120° apart | 3 |
| `split-complementary` | Complement's neighbors | 3 |
| `tetradic` | Rectangle on wheel | 4 |
| `mono` | Single hue, varied lightness | N |
| `all` | All of the above | — |

## Export Examples

### CSS Variables
```css
:root {
  --palette-primary: #3498db;
  --palette-secondary: #db7734;
  --palette-accent1: #34db7a;
  --palette-accent2: #db3498;
}
```

### Tailwind Config
```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: '#3498db',
        secondary: '#db7734',
        accent1: '#34db7a',
        accent2: '#db3498',
      }
    }
  }
}
```

## Requirements

- Python 3.8+
- No external dependencies (uses only stdlib: `colorsys`, `json`, `argparse`)

## License

MIT
