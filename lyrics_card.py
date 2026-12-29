#!/usr/bin/env python3
"""
Lyrics Genius Card Maker
------------------------
Create a Genius-inspired lyrics card from any photo + lyrics text.
"""

from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance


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

    # Last resort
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
        # Stronger toward the bottom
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
    # Soft shadow
    draw.text((x + shadow_offset[0], y + shadow_offset[1]), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


def make_lyrics_card(
    image_path: str | Path,
    lyrics: str,
    title: Optional[str] = None,
    artist: Optional[str] = None,
    output_path: str | Path = "lyrics_card.png",
    target_width: int = 1080,
    font_size: int = 42,
    padding: int = 60,
) -> Path:
    """
    Generate a Genius-style lyrics card.

    Returns the path to the saved image.
    """
    image_path = Path(image_path)
    output_path = Path(output_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Load and prepare background
    bg = Image.open(image_path).convert("RGB")

    # Resize to target width while keeping aspect ratio, then crop to a nice card ratio
    # Target roughly 4:5 or Instagram-friendly portrait, but keep flexibility
    aspect = bg.height / bg.width
    target_height = int(target_width * max(aspect, 1.15))  # slightly taller than square

    bg = bg.resize((target_width, int(target_width * aspect)), Image.Resampling.LANCZOS)

    # Center-crop to target_height if needed
    if bg.height > target_height:
        top = (bg.height - target_height) // 2
        bg = bg.crop((0, top, target_width, top + target_height))
    else:
        # Pad with blurred version if image is too short
        new_bg = Image.new("RGB", (target_width, target_height), (20, 20, 20))
        paste_y = (target_height - bg.height) // 2
        new_bg.paste(bg, (0, paste_y))
        bg = new_bg

    width, height = bg.size

    # Slightly darken the whole image for mood
    enhancer = ImageEnhance.Brightness(bg)
    bg = enhancer.enhance(0.85)

    # Convert to RGBA for overlay work
    card = bg.convert("RGBA")

    # Add soft dark gradient from bottom
    gradient = create_gradient_overlay(width, height, strength=0.82)
    card = Image.alpha_composite(card, gradient)

    draw = ImageDraw.Draw(card)

    # Fonts
    title_font = load_font(int(font_size * 0.7), bold=True)
    artist_font = load_font(int(font_size * 0.55), bold=False)
    lyrics_font = load_font(font_size, bold=True)

    max_text_width = width - 2 * padding

    # Prepare text blocks
    y = height - padding

    # Lyrics (bottom-up)
    lyrics_clean = lyrics.strip().replace("\\n", "\n")
    lyric_lines: List[str] = []
    for paragraph in lyrics_clean.split("\n"):
        if paragraph.strip():
            lyric_lines.extend(wrap_text(paragraph.strip(), lyrics_font, max_text_width, draw))
        else:
            lyric_lines.append("")  # preserve blank lines lightly

    # Remove trailing empty lines
    while lyric_lines and not lyric_lines[-1].strip():
        lyric_lines.pop()

    line_height = int(font_size * 1.35)
    total_lyrics_height = len(lyric_lines) * line_height

    # Title + artist height estimate
    header_height = 0
    if title or artist:
        header_height = int(font_size * 1.8)

    # Position lyrics so the block sits nicely in the lower portion
    start_y = height - padding - total_lyrics_height - (header_height + 20 if header_height else 0)

    # Draw lyrics
    current_y = start_y
    for line in lyric_lines:
        if line.strip():
            # Center each line
            bbox = draw.textbbox((0, 0), line, font=lyrics_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            draw_text_with_shadow(draw, (x, current_y), line, lyrics_font)
        current_y += line_height

    # Draw title + artist above lyrics
    if title or artist:
        header_y = start_y - header_height

        if title:
            title_text = title.strip().upper()
            bbox = draw.textbbox((0, 0), title_text, font=title_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            draw_text_with_shadow(
                draw, (x, header_y), title_text, title_font, fill=(255, 255, 255)
            )
            header_y += int(font_size * 0.85)

        if artist:
            artist_text = artist.strip()
            bbox = draw.textbbox((0, 0), artist_text, font=artist_font)
            text_w = bbox[2] - bbox[0]
            x = (width - text_w) // 2
            # Slightly muted color for artist
            draw_text_with_shadow(
                draw, (x, header_y), artist_text, artist_font, fill=(220, 220, 220)
            )

    # Optional subtle border
    border = ImageDraw.Draw(card)
    border.rectangle([0, 0, width - 1, height - 1], outline=(255, 255, 255, 30), width=2)

    # Convert back to RGB and save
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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a Genius-style lyrics card from a photo + lyrics.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """
            Examples:
              python lyrics_card.py -i photo.jpg -l "Hello from the other side" -t "Hello" -a "Adele"
              python lyrics_card.py -i cover.jpg --title "Bohemian Rhapsody" --artist "Queen"
            """
        ),
    )
    parser.add_argument("-i", "--image", required=True, help="Path to the background photo")
    parser.add_argument("-l", "--lyrics", help="Lyrics text (use \\n for newlines). If omitted, you will be prompted.")
    parser.add_argument("-t", "--title", help="Song title")
    parser.add_argument("-a", "--artist", help="Artist name")
    parser.add_argument("-o", "--output", default="lyrics_card.png", help="Output image path")
    parser.add_argument("--width", type=int, default=1080, help="Output width in pixels (default: 1080)")
    parser.add_argument("--font-size", type=int, default=42, help="Base font size for lyrics (default: 42)")
    parser.add_argument("--padding", type=int, default=60, help="Padding around text (default: 60)")

    args = parser.parse_args()

    lyrics = args.lyrics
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
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
