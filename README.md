# Lyrics Genius Card Maker

A simple Python tool that turns any photo into a **Genius-style lyrics card**.  
You choose the image, provide the lyrics (and optional song title / artist), and the script generates a polished shareable card.

## Features

- Overlay multi-line lyrics on any photo
- Optional song title + artist header
- Automatic dark gradient overlay for readability
- Text shadow + subtle styling that approximates Genius aesthetic
- Adjustable font size, padding, and output size
- CLI interface — easy to script or use interactively

## Requirements

- Python 3.9+
- Pillow

```bash
pip install -r requirements.txt
```

## Quick Start

```bash
python lyrics_card.py \
  --image path/to/your/photo.jpg \
  --lyrics "I got a feeling that tonight's gonna be a good night" \
  --title "I Gotta Feeling" \
  --artist "Black Eyed Peas" \
  --output my_card.png
```

### Interactive mode

If you omit `--lyrics`, the script will prompt you to paste the lyrics (end with an empty line or Ctrl+D / Ctrl+Z).

```bash
python lyrics_card.py --image photo.jpg --title "Song" --artist "Artist"
```

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `--image` / `-i` | Path to background photo | **required** |
| `--lyrics` / `-l` | Lyrics text (use `\n` for new lines) | prompt if omitted |
| `--title` / `-t` | Song title | none |
| `--artist` / `-a` | Artist name | none |
| `--output` / `-o` | Output filename | `lyrics_card.png` |
| `--width` | Output width in pixels | 1080 |
| `--font-size` | Base font size for lyrics | 42 |
| `--padding` | Padding around text area | 60 |

## Example Output Style

- Full-bleed background image (resized / cropped to fit)
- Soft dark gradient from bottom upward so white text remains readable
- Bold white lyrics with slight drop shadow
- Smaller title + artist line above the lyrics (if provided)
- Clean, modern look inspired by Genius annotation cards and social media lyric posts

## Project Structure

```
lyrics-genius-card-maker/
├── lyrics_card.py      # Main script
├── requirements.txt
├── README.md
└── examples/           # (optional) sample images & outputs
```

## License

MIT — do whatever you want with it.

---

Made for quick creative lyric cards. Feel free to fork and extend (add custom fonts, color themes, QR codes, etc.).
