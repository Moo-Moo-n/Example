# Manual Blackjack Counter

This project provides a lightweight desktop application for practicing manual blackjack card counting. The interface includes both Hi-Lo and Wong Halves systems along with undo support, shoe management, and running/true count tracking.

## Requirements

- Python 3.10+
- Tkinter (bundled with standard Python installers on Windows and macOS; Linux distributions may require `python3-tk`).

## Running the application

```bash
python app.py
```

The window is resizable, starting with a menu that lets you choose between Hi-Lo and Wong Halves counting modes. Each mode shows the running and true counts, a history of the cards you have entered, and controls for undoing entries or resetting the shoe.

### Hi-Lo mode

- The **Low** button represents low cards (2–6) and increments the running count by +1.
- The **Hi** button represents high cards (10–Ace) and decrements the running count by −1.

### Wong Halves mode

- Card buttons (2–Ace) use the Wong Halves weights.
- The **Low** button applies a quick +0.5 adjustment, while **Hi** applies −1 to reflect commonly tracked extremes.

A deck selector at the top of each mode updates the true count calculation for shoes between 1 and 12 decks.

## Building a standalone executable

You can create a distributable executable with [PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller --onefile app.py
```

The resulting executable will be placed inside the `dist/` directory.

## License

MIT
