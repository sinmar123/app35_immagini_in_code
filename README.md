# Image Inserter per Claude Code Desktop

Script Python per catturare e inserire facilmente immagini mentre usi Claude Code.

## Funzionalità

- Screenshot schermo intero
- Screenshot area selezionata
- Screenshot finestra attiva
- Selezione file esistenti
- Copia automatica del percorso negli appunti
- Monitoraggio directory per nuove immagini
- Conversione in base64

## Requisiti

- Python 3.6+
- Un tool per screenshot:
  - Linux: `scrot`, `maim`, `gnome-screenshot`, o `spectacle`
  - macOS: incluso (`screencapture`)
- Tool per appunti:
  - Linux X11: `xclip`
  - Linux Wayland: `wl-copy`
  - macOS: incluso (`pbcopy`)

### Installazione dipendenze Linux (Ubuntu/Debian)

```bash
sudo apt install scrot xclip
```

### Installazione dipendenze Linux (Fedora)

```bash
sudo dnf install scrot xclip
```

### Installazione dipendenze Linux (Arch)

```bash
sudo pacman -S scrot xclip
```

## Uso

### Menu interattivo

```bash
python image_inserter.py
```

### Comandi diretti

```bash
# Screenshot schermo intero
python image_inserter.py --full

# Screenshot area selezionata
python image_inserter.py --select

# Screenshot finestra attiva
python image_inserter.py --window

# Copia percorso file esistente
python image_inserter.py --copy ~/immagine.png

# Monitoraggio directory
python image_inserter.py --watch

# Converti in base64
python image_inserter.py --base64 ~/immagine.png
```

### Opzioni

| Opzione | Descrizione |
|---------|-------------|
| `-o, --output-dir` | Directory per salvare le immagini |
| `-f, --full` | Screenshot schermo intero |
| `-s, --select` | Screenshot area selezionata |
| `-w, --window` | Screenshot finestra attiva |
| `--watch` | Monitora directory per nuove immagini |
| `-c, --copy` | Copia percorso file negli appunti |
| `-b, --base64` | Converti immagine in base64 |

## Integrazione con Claude Code

### Metodo 1: Copia percorso

1. Esegui uno screenshot con lo script
2. Il percorso viene copiato automaticamente negli appunti
3. Incolla il percorso nella chat di Claude Code
4. Claude Code leggerà l'immagine

### Metodo 2: Monitoraggio directory

1. Avvia lo script in modalità watch: `python image_inserter.py --watch`
2. Salva o copia immagini nella directory monitorata
3. Il percorso viene automaticamente copiato negli appunti
4. Incolla in Claude Code

### Metodo 3: Scorciatoie da tastiera

Configura scorciatoie da tastiera nel tuo sistema per i comandi:

```bash
# Esempio per i3/sway
bindsym Print exec python ~/image_inserter.py --full
bindsym Shift+Print exec python ~/image_inserter.py --select
```

## Directory predefinita

Le immagini vengono salvate in:
```
~/claude_code_images/
```

Puoi cambiarla con l'opzione `--output-dir`.

## Licenza

MIT
