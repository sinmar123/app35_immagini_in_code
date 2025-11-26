#!/usr/bin/env python3
"""
Image Inserter per Claude Code Desktop
=======================================
Script per catturare e inserire immagini durante l'uso di Claude Code.

Funzionalità:
- Cattura screenshot (schermo intero o area selezionata)
- Seleziona immagini esistenti
- Copia percorso negli appunti
- Monitora cartella per nuove immagini

Uso:
    python image_inserter.py [--watch] [--output-dir DIR]
"""

import os
import sys
import time
import subprocess
import argparse
import base64
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional

# Directory di default per le immagini
DEFAULT_OUTPUT_DIR = Path.home() / "claude_code_images"


def ensure_output_dir(output_dir: Path) -> Path:
    """Crea la directory di output se non esiste."""
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def generate_filename(prefix: str = "screenshot") -> str:
    """Genera un nome file con timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.png"


def copy_to_clipboard_text(text: str) -> bool:
    """Copia testo negli appunti."""
    try:
        # Linux (X11)
        if shutil.which("xclip"):
            process = subprocess.Popen(
                ["xclip", "-selection", "clipboard"],
                stdin=subprocess.PIPE
            )
            process.communicate(text.encode())
            return True
        # Linux (Wayland)
        elif shutil.which("wl-copy"):
            process = subprocess.Popen(["wl-copy"], stdin=subprocess.PIPE)
            process.communicate(text.encode())
            return True
        # macOS
        elif shutil.which("pbcopy"):
            process = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
            process.communicate(text.encode())
            return True
        # Windows
        elif sys.platform == "win32":
            import subprocess
            subprocess.run(["clip"], input=text.encode(), check=True)
            return True
    except Exception as e:
        print(f"Errore copia appunti: {e}")
    return False


def copy_image_to_clipboard(image_path: Path) -> bool:
    """Copia immagine negli appunti."""
    try:
        # Linux (X11)
        if shutil.which("xclip"):
            subprocess.run([
                "xclip", "-selection", "clipboard",
                "-target", "image/png",
                "-i", str(image_path)
            ], check=True)
            return True
        # Linux (Wayland)
        elif shutil.which("wl-copy"):
            subprocess.run([
                "wl-copy", "--type", "image/png"
            ], stdin=open(image_path, "rb"), check=True)
            return True
        # macOS - usa osascript per copiare immagine
        elif sys.platform == "darwin":
            script = f'''
            set theFile to POSIX file "{image_path}"
            set theImage to read theFile as «class PNGf»
            set the clipboard to theImage
            '''
            subprocess.run(["osascript", "-e", script], check=True)
            return True
    except Exception as e:
        print(f"Errore copia immagine: {e}")
    return False


def take_screenshot_full(output_dir: Path) -> Optional[Path]:
    """Cattura screenshot schermo intero."""
    filename = generate_filename("fullscreen")
    output_path = output_dir / filename

    try:
        # Linux con scrot
        if shutil.which("scrot"):
            subprocess.run(["scrot", str(output_path)], check=True)
            return output_path
        # Linux con gnome-screenshot
        elif shutil.which("gnome-screenshot"):
            subprocess.run([
                "gnome-screenshot", "-f", str(output_path)
            ], check=True)
            return output_path
        # Linux con spectacle (KDE)
        elif shutil.which("spectacle"):
            subprocess.run([
                "spectacle", "-b", "-n", "-o", str(output_path)
            ], check=True)
            return output_path
        # Linux con maim
        elif shutil.which("maim"):
            subprocess.run(["maim", str(output_path)], check=True)
            return output_path
        # macOS
        elif shutil.which("screencapture"):
            subprocess.run(["screencapture", str(output_path)], check=True)
            return output_path
        # Linux con import (ImageMagick)
        elif shutil.which("import"):
            subprocess.run([
                "import", "-window", "root", str(output_path)
            ], check=True)
            return output_path
        else:
            print("Nessun tool screenshot trovato!")
            print("Installa uno di: scrot, gnome-screenshot, maim, spectacle")
            return None
    except Exception as e:
        print(f"Errore screenshot: {e}")
        return None


def take_screenshot_selection(output_dir: Path) -> Optional[Path]:
    """Cattura screenshot di area selezionata."""
    filename = generate_filename("selection")
    output_path = output_dir / filename

    try:
        # Linux con scrot
        if shutil.which("scrot"):
            print("Seleziona l'area da catturare...")
            subprocess.run(["scrot", "-s", str(output_path)], check=True)
            return output_path
        # Linux con gnome-screenshot
        elif shutil.which("gnome-screenshot"):
            subprocess.run([
                "gnome-screenshot", "-a", "-f", str(output_path)
            ], check=True)
            return output_path
        # Linux con spectacle (KDE)
        elif shutil.which("spectacle"):
            subprocess.run([
                "spectacle", "-r", "-b", "-n", "-o", str(output_path)
            ], check=True)
            return output_path
        # Linux con maim + slop
        elif shutil.which("maim") and shutil.which("slop"):
            print("Seleziona l'area da catturare...")
            subprocess.run(["maim", "-s", str(output_path)], check=True)
            return output_path
        # macOS
        elif shutil.which("screencapture"):
            print("Seleziona l'area da catturare...")
            subprocess.run(["screencapture", "-i", str(output_path)], check=True)
            return output_path
        # Linux con import (ImageMagick)
        elif shutil.which("import"):
            print("Clicca e trascina per selezionare l'area...")
            subprocess.run(["import", str(output_path)], check=True)
            return output_path
        else:
            print("Nessun tool screenshot con selezione trovato!")
            return None
    except Exception as e:
        print(f"Errore screenshot selezione: {e}")
        return None


def take_screenshot_window(output_dir: Path) -> Optional[Path]:
    """Cattura screenshot della finestra attiva."""
    filename = generate_filename("window")
    output_path = output_dir / filename

    try:
        # Linux con scrot
        if shutil.which("scrot"):
            subprocess.run(["scrot", "-u", str(output_path)], check=True)
            return output_path
        # Linux con gnome-screenshot
        elif shutil.which("gnome-screenshot"):
            subprocess.run([
                "gnome-screenshot", "-w", "-f", str(output_path)
            ], check=True)
            return output_path
        # Linux con spectacle
        elif shutil.which("spectacle"):
            subprocess.run([
                "spectacle", "-a", "-b", "-n", "-o", str(output_path)
            ], check=True)
            return output_path
        # macOS
        elif shutil.which("screencapture"):
            subprocess.run(["screencapture", "-w", str(output_path)], check=True)
            return output_path
        else:
            print("Nessun tool per screenshot finestra trovato!")
            return None
    except Exception as e:
        print(f"Errore screenshot finestra: {e}")
        return None


def image_to_base64(image_path: Path) -> str:
    """Converte immagine in base64."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def watch_directory(watch_dir: Path, callback):
    """Monitora directory per nuove immagini."""
    print(f"Monitoraggio directory: {watch_dir}")
    print("Premi Ctrl+C per uscire\n")

    known_files = set(watch_dir.glob("*.png"))
    known_files.update(watch_dir.glob("*.jpg"))
    known_files.update(watch_dir.glob("*.jpeg"))
    known_files.update(watch_dir.glob("*.gif"))
    known_files.update(watch_dir.glob("*.webp"))

    try:
        while True:
            current_files = set(watch_dir.glob("*.png"))
            current_files.update(watch_dir.glob("*.jpg"))
            current_files.update(watch_dir.glob("*.jpeg"))
            current_files.update(watch_dir.glob("*.gif"))
            current_files.update(watch_dir.glob("*.webp"))

            new_files = current_files - known_files
            for new_file in new_files:
                print(f"\nNuova immagine: {new_file.name}")
                callback(new_file)

            known_files = current_files
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nMonitoraggio terminato.")


def interactive_menu(output_dir: Path):
    """Menu interattivo per le operazioni."""
    ensure_output_dir(output_dir)

    while True:
        print("\n" + "=" * 50)
        print("  IMAGE INSERTER per Claude Code")
        print("=" * 50)
        print(f"  Directory immagini: {output_dir}")
        print("-" * 50)
        print("  1. Screenshot schermo intero")
        print("  2. Screenshot area selezionata")
        print("  3. Screenshot finestra attiva")
        print("  4. Seleziona file esistente")
        print("  5. Elenca immagini salvate")
        print("  6. Apri directory immagini")
        print("  7. Monitora directory")
        print("  0. Esci")
        print("-" * 50)

        try:
            choice = input("Scelta: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nArrivederci!")
            break

        if choice == "0":
            print("Arrivederci!")
            break

        elif choice == "1":
            path = take_screenshot_full(output_dir)
            if path:
                print(f"\nScreenshot salvato: {path}")
                copy_to_clipboard_text(str(path))
                print("Percorso copiato negli appunti!")

        elif choice == "2":
            path = take_screenshot_selection(output_dir)
            if path:
                print(f"\nScreenshot salvato: {path}")
                copy_to_clipboard_text(str(path))
                print("Percorso copiato negli appunti!")

        elif choice == "3":
            path = take_screenshot_window(output_dir)
            if path:
                print(f"\nScreenshot salvato: {path}")
                copy_to_clipboard_text(str(path))
                print("Percorso copiato negli appunti!")

        elif choice == "4":
            print("\nInserisci il percorso del file:")
            try:
                file_path = input("> ").strip()
                if file_path:
                    path = Path(file_path).expanduser().resolve()
                    if path.exists():
                        copy_to_clipboard_text(str(path))
                        print(f"Percorso copiato: {path}")
                    else:
                        print(f"File non trovato: {path}")
            except (EOFError, KeyboardInterrupt):
                continue

        elif choice == "5":
            images = list(output_dir.glob("*.png"))
            images.extend(output_dir.glob("*.jpg"))
            images.extend(output_dir.glob("*.jpeg"))
            images.extend(output_dir.glob("*.gif"))
            images.extend(output_dir.glob("*.webp"))
            images.sort(key=lambda x: x.stat().st_mtime, reverse=True)

            if images:
                print(f"\nImmagini in {output_dir}:")
                for i, img in enumerate(images[:10], 1):
                    size_kb = img.stat().st_size / 1024
                    mtime = datetime.fromtimestamp(img.stat().st_mtime)
                    print(f"  {i}. {img.name} ({size_kb:.1f}KB) - {mtime:%Y-%m-%d %H:%M}")

                print("\nInserisci numero per copiare percorso (o invio per tornare):")
                try:
                    sel = input("> ").strip()
                    if sel.isdigit() and 1 <= int(sel) <= len(images):
                        selected = images[int(sel) - 1]
                        copy_to_clipboard_text(str(selected))
                        print(f"Percorso copiato: {selected}")
                except (EOFError, KeyboardInterrupt):
                    continue
            else:
                print(f"\nNessuna immagine in {output_dir}")

        elif choice == "6":
            # Apri file manager
            if shutil.which("xdg-open"):
                subprocess.run(["xdg-open", str(output_dir)])
            elif shutil.which("open"):  # macOS
                subprocess.run(["open", str(output_dir)])
            elif sys.platform == "win32":
                os.startfile(str(output_dir))
            print(f"Aperta directory: {output_dir}")

        elif choice == "7":
            def on_new_image(path):
                copy_to_clipboard_text(str(path))
                print(f"Percorso copiato negli appunti!")
            watch_directory(output_dir, on_new_image)


def main():
    parser = argparse.ArgumentParser(
        description="Image Inserter per Claude Code Desktop",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  %(prog)s                    # Avvia menu interattivo
  %(prog)s --full             # Screenshot schermo intero
  %(prog)s --select           # Screenshot area selezionata
  %(prog)s --watch            # Monitora directory per nuove immagini
  %(prog)s --copy FILE        # Copia percorso file negli appunti
        """
    )

    parser.add_argument(
        "--output-dir", "-o",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory per salvare immagini (default: {DEFAULT_OUTPUT_DIR})"
    )
    parser.add_argument(
        "--full", "-f",
        action="store_true",
        help="Screenshot schermo intero"
    )
    parser.add_argument(
        "--select", "-s",
        action="store_true",
        help="Screenshot area selezionata"
    )
    parser.add_argument(
        "--window", "-w",
        action="store_true",
        help="Screenshot finestra attiva"
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Monitora directory per nuove immagini"
    )
    parser.add_argument(
        "--copy", "-c",
        type=Path,
        help="Copia percorso file negli appunti"
    )
    parser.add_argument(
        "--base64", "-b",
        type=Path,
        help="Converti immagine in base64 e copia"
    )

    args = parser.parse_args()

    output_dir = ensure_output_dir(args.output_dir)

    # Modalità comando singolo
    if args.full:
        path = take_screenshot_full(output_dir)
        if path:
            print(path)
            copy_to_clipboard_text(str(path))

    elif args.select:
        path = take_screenshot_selection(output_dir)
        if path:
            print(path)
            copy_to_clipboard_text(str(path))

    elif args.window:
        path = take_screenshot_window(output_dir)
        if path:
            print(path)
            copy_to_clipboard_text(str(path))

    elif args.copy:
        path = args.copy.expanduser().resolve()
        if path.exists():
            copy_to_clipboard_text(str(path))
            print(f"Percorso copiato: {path}")
        else:
            print(f"File non trovato: {path}")
            sys.exit(1)

    elif args.base64:
        path = args.base64.expanduser().resolve()
        if path.exists():
            b64 = image_to_base64(path)
            copy_to_clipboard_text(b64)
            print(f"Base64 copiato ({len(b64)} caratteri)")
        else:
            print(f"File non trovato: {path}")
            sys.exit(1)

    elif args.watch:
        def on_new_image(path):
            copy_to_clipboard_text(str(path))
            print(f"Percorso copiato negli appunti!")
        watch_directory(output_dir, on_new_image)

    else:
        # Modalità interattiva
        interactive_menu(output_dir)


if __name__ == "__main__":
    main()
