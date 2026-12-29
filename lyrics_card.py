#!/usr/bin/env python3
"""
Lyrics Genius Card Maker
------------------------
Create a Genius-inspired lyrics card from any photo + lyrics.
Supports automatic lyrics fetching via the free lyrics.ovh API.
"""

from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path
from typing import List, Optional, Tuple
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFont, ImageEnhance


# ---------------------------------------------------------------------------
# Lyrics fetching (free API)
# ---------------------------------------------------------------------------

def fetch_lyrics(artist: str, title: str, timeout: int = 10) -> Optional[str]:
    """
    Fetch lyrics from the free public API: https://lyrics.ovh

    Returns the lyrics string or None if not found / error.
    """
    artist = artist.strip()
    title = title.strip()
    if not artist or not title:
        return None

    url = f"https://api.lyrics.ovh/v1/{quote(artist)}/{quote(title)}"

    try:
        print(f"→ Fetching lyrics for “{title}” by {artist} …")
        resp = requests.get(url, timeout=timeout)
        if resp.status_code == 200:
            data = resp.json()
            lyrics = data.get("lyrics", "").strip()
            if lyrics:
                # Clean common artifacts
                lyrics = lyrics.replace("\r\n", "\n").replace("\r", "\n")
                # Remove excessive blank lines
                lines = [ln.rstrip() for ln in lyrics.split("\n")]
                cleaned = []
                prev_empty = False
                for ln in lines:
                    if ln.strip() == "":
                        if not prev_empty:
                            cleaned.append("")
                        prev_empty = True
                    else:
                        cleaned.append(ln)
                        prev_empty = False
                return "\n".join(cleaned).strip()
            return None
        elif resp.status_code == 404:
            print(f"  ✗ Song not found on lyrics.ovh")
            return None
        else:
            print(f"  ✗ API returned status {resp.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"  ✗ Network error while fetching lyrics: {e}")
        return None


# ---------------------------------------------------------------------------
# Font & drawing helpers
# ---------------------------------------------------------------------------

def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Try to load a nice system font; fall back to default."""
    candidates = []
    if bold:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        ]

    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except Exception:
            continue

    try:
        return ImageFont.truetype("arial.ttf", size=size)
    except Exception:
        return ImageFont.load_default()


def wrap_text(text: str, font: ImageFont.ImageFont, max_width: int, draw: ImageDraw.ImageDraw) -> List[str]:
    """Word-wrap text to fit max_width."""
    words = text.replace("\\n", "\n").split()
    lines: List[str] = []
    current: List[str] = []

    for word in words:
        test = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def create_gradient_overlay(width: int, height: int, strength: float = 0.75) -> Image.Image:
    """Create a soft dark gradient from bottom to top for text readability."""
    gradient = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(gradient)

    for y in range(height):
        alpha = int(255 * strength * (y / height) ** 1.4)
        draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha))

    return gradient


def draw_text_with_shadow(
    draw: ImageDraw.ImageDraw,
    position: Tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    fill: Tuple[int, int, int] = (255, 255, 255),
    shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 180),
    shadow_offset: Tuple[int, int] = (2, 2),
) -> None:
    x, y = position
    draw.text((x + shadow_offset[0], y + shadow_offset[1]), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


# ---------------------------------------------------------------------------
# Card generation
# ---------------------------------------------------------------------------

def make_lyrics_card(
    image_path: str | Path,
    lyrics: str,
    title: Optional[str] = None,
    artist: Optional[str] = None,
    output_path: str | Path = "lyrics_card.png",
    target_width: int = 1080,
    font_size: int = 42,
    padding: int = 60,
    max_lines: int = 12,
) -> Path:
    """
    Generate a Genius-style lyrics card.

    Returns the path to the saved image.
    """
    image_path = Path(image_path)
    output_path = Path(output_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    bg = Image.open(image_path).convert("RGB")

    aspect = bg.height / bg.width
    target_height = int(target_width * max(aspect, 1.15))

    bg = bg.resize((target_width, int(target_width * aspect)), Image.Resampling.LANCZOS)

    if bg.height > target_height:
        top = (bg.height - target_height) // 2
        bg = bg.crop((0, top, target_width, top + target_height))
    else:
        new_bg = Image.new("RGB", (target_width, target_height), (20, 20, 20))
        paste_y = (target_height - bg.height) // 2
        new_bg.paste(bg, (0, paste_y))
        bg = new_bg

    width, height = bg.size

    enhancer = ImageEnhance.Brightness(bg)
    bg = enhancer.enhance(0.85)

    card = bg.convert("RGBA")
    gradient = create_gradient_overlay(width, height, strength=0.82)
    card = Image.alpha_composite(card, gradient)

    draw = ImageDraw.Draw(card)

    title_font = load_font(int(font_size * 0.7), bold=True)
    artist_font = load_font(int(font_size * 0.55), bold=False)
    lyrics_font = load_font(font_size, bold=True)

    max_text_width = width - 2 * padding

    # Prepare lyrics lines
    lyrics_clean = lyrics.strip().replace("\\n", "\n")
    lyric_lines: List[str] = []
    for paragraph in lyrics_clean.split("\n"):
        if paragraph.strip():
            lyric_lines.extend(wrap_text(paragraph.strip(), lyrics_font, max_text_width, draw))
        else:
            lyric_lines.append("")

    while lyric_lines and not lyric_lines[-1].strip():
        lyric_lines.pop()

    # Limit number of lines so the card stays readable
    if len(lyric_lines) > max_lines:
        lyric_lines = lyric_lines[:max_lines]
        lyric_lines[-1] = lyric_lines[-1].rstrip() + " …"

    line_height = int(font_size * 1.35)
    total_lyrics_height = len(lyric_lines) * line_height

    header_height = 0
    if title or artist:
        header_height = int(font_size * 1.8)

    start_y = height - padding - total_lyrics_height - (header_height + 20 if header_height else 0)

    # Draw lyrics
    current_y = start_y
    for line in lyric_lines:
        if line.strip():
            bbox = draw.textbbox((0, 0), line, font=lyrics_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            draw_text_with_shadow(draw, (x, current_y), line, lyrics_font)
        current_y += line_height

    # Draw title + artist
    if title or artist:
        header_y = start_y - header_height

        if title:
            title_text = title.strip().upper()
            bbox = draw.textbbox((0, 0), title_text, font=title_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            draw_text_with_shadow(draw, (x, header_y), title_text, title_font, fill=(255, 255, 255))
            header_y += int(font_size * 0.85)

        if artist:
            artist_text = artist.strip()
            bbox = draw.textbbox((0, 0), artist_text, font=artist_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            draw_text_with_shadow(draw, (x, header_y), artist_text, artist_font, fill=(220, 220, 220))

    # Subtle border
    border = ImageDraw.Draw(card)
    border.rectangle([0, 0, width - 1, height - 1], outline=(255, 255, 255, 30), width=2)

    final = card.convert("RGB")
    final.save(output_path, quality=95, optimize=True)
    print(f"✓ Card saved → {output_path.resolve()}")
    return output_path


def read_lyrics_interactive() -> str:
    print("Paste the lyrics below. Finish with an empty line or Ctrl+D / Ctrl+Z:\n")
    lines = []
    try:
        while True:
            line = input()
            if line == "" and lines:
                break
            lines.append(line)
    except EOFError:
        pass
    return "\n".join(lines).strip()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a Genius-style lyrics card from a photo + lyrics (auto-fetch or manual).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """
            Examples:
              # Automatic lyrics fetch (recommended)
              python lyrics_card.py -i photo.jpg -a "Adele" -t "Hello"

              # Manual lyrics
              python lyrics_card.py -i photo.jpg -l "Hello from the other side" -t "Hello" -a "Adele"

              # Interactive paste
              python lyrics_card.py -i cover.jpg --title "Bohemian Rhapsody" --artist "Queen"
            """
        ),
    )
    parser.add_argument("-i", "--image", required=True, help="Path to the background photo")
    parser.add_argument("-a", "--artist", help="Artist name (used for API fetch + display)")
    parser.add_argument("-t", "--title", help="Song title (used for API fetch + display)")
    parser.add_argument("-l", "--lyrics", help="Manual lyrics text (use \\n for newlines). Overrides API fetch.")
    parser.add_argument("-o", "--output", default="lyrics_card.png", help="Output image path")
    parser.add_argument("--width", type=int, default=1080, help="Output width in pixels (default: 1080)")
    parser.add_argument("--font-size", type=int, default=42, help="Base font size for lyrics (default: 42)")
    parser.add_argument("--padding", type=int, default=60, help="Padding around text (default: 60)")
    parser.add_argument("--max-lines", type=int, default=12, help="Max lyric lines to display (default: 12)")

    args = parser.parse_args()

    lyrics = args.lyrics

    # Priority: manual lyrics > API fetch > interactive prompt
    if not lyrics and args.artist and args.title:
        lyrics = fetch_lyrics(args.artist, args.title)
        if lyrics:
            print(f"  ✓ Lyrics found ({len(lyrics.splitlines())} lines)")
        else:
            print("  → Falling back to interactive input…")
            lyrics = read_lyrics_interactive()

    if not lyrics:
        lyrics = read_lyrics_interactive()

    if not lyrics:
        print("No lyrics provided. Exiting.", file=sys.stderr)
        sys.exit(1)

    try:
        make_lyrics_card(
            image_path=args.image,
            lyrics=lyrics,
            title=args.title,
            artist=args.artist,
            output_path=args.output,
            target_width=args.width,
            font_size=args.font_size,
            padding=args.padding,
            max_lines=args.max_lines,
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
