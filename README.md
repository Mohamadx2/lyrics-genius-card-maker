# Lyrics Genius Card Maker

A simple Python tool that turns any photo into a **Genius-style lyrics card**.  
You choose the image, provide (or automatically fetch) the lyrics, and the script generates a polished shareable card.

## Features

- **Free lyrics API** (lyrics.ovh) — just give artist + song title and it fetches the lyrics automatically
- Manual lyrics input still supported
- Overlay multi-line lyrics on any photo
- Optional song title + artist header
- Automatic dark gradient overlay for readability
- Text shadow + subtle styling that approximates Genius aesthetic
- Adjustable font size, padding, and output size
- Clean CLI interface

## Requirements

- Python 3.9+
- Pillow + requests

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Automatic lyrics fetch (recommended)

```bash
python lyrics_card.py \
  --image path/to/your/photo.jpg \
  --artist "Black Eyed Peas" \
  --title "I Gotta Feeling" \
  --output my_card.png
```

The script will call the free **lyrics.ovh** API and pull the lyrics for you.

### 2. Manual lyrics

```bash
python lyrics_card.py \
  --image photo.jpg \
  --lyrics "I got a feeling that tonight's gonna be a good night" \
  --title "I Gotta Feeling" \
  --artist "Black Eyed Peas"
```

### 3. Interactive mode

If you omit both `--lyrics` and the artist/title pair, the script will prompt you to paste lyrics.

```bash
python lyrics_card.py --image photo.jpg --title "Song" --artist "Artist"
```

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `--image` / `-i` | Path to background photo | **required** |
| `--artist` / `-a` | Artist name (used for API fetch + display) | none |
| `--title` / `-t` | Song title (used for API fetch + display) | none |
| `--lyrics` / `-l` | Manual lyrics text (use `\n` for new lines) | auto-fetch or prompt |
| `--output` / `-o` | Output filename | `lyrics_card.png` |
| `--width` | Output width in pixels | 1080 |
| `--font-size` | Base font size for lyrics | 42 |
| `--padding` | Padding around text area | 60 |
| `--max-lines` | Maximum number of lyric lines to show (truncates longer songs) | 12 |

## How the free API works

This project uses the excellent free public API from **lyrics.ovh**:

```
GET https://api.lyrics.ovh/v1/{artist}/{title}
```

- No API key required
- No registration
- Returns plain lyrics text
- Very good coverage of popular songs

If the song is not found, the script will tell you and fall back to interactive input (or exit cleanly).

## Example Output Style

- Full-bleed background image (resized / cropped to fit)
- Soft dark gradient from bottom upward so white text remains readable
- Bold white lyrics with slight drop shadow
- Smaller title + artist line above the lyrics
- Clean, modern look inspired by Genius annotation cards and social media lyric posts

## Project Structure

```
lyrics-genius-card-maker/
├── lyrics_card.py      # Main script
├── requirements.txt
├── README.md
└── .gitignore
```

## License

MIT — do whatever you want with it.

---

Made for quick creative lyric cards. The free lyrics.ovh integration makes it especially convenient — just drop a photo and a song name.
