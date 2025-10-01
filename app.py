import tkinter as tk
from tkinter import ttk


CARD_VALUES_HILO = {
    "Low": 1,  # 2-6
    "High": -1,  # 10-A
}

CARD_VALUES_WONG_HALVES = {
    "2": 0.5,
    "3": 1,
    "4": 1,
    "5": 1.5,
    "6": 1,
    "7": 0.5,
    "8": 0,
    "9": -0.5,
    "10": -1,
    "J": -1,
    "Q": -1,
    "K": -1,
    "A": -1,
}


class CountingFrame(ttk.Frame):
    """Shared layout and behaviour for the two counting modes."""

    def __init__(self, master, *, mode_name, low_delta, high_delta, card_values=None, show_card_buttons=False):
        super().__init__(master)
        self.mode_name = mode_name
        self.low_delta = low_delta
        self.high_delta = high_delta
        self.card_values = card_values or {}
        self.show_card_buttons = show_card_buttons

        self.history = []
        self.running_count = 0.0
        self.cards_seen = 0
        self.total_cards = 6 * 52

        self.history_var = tk.StringVar()
        self.running_count_var = tk.StringVar()
        self.true_count_var = tk.StringVar()
        self.decks_var = tk.IntVar(value=6)

        self._build_layout()
        self._update_display()

    def _build_layout(self):
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=3)
        self.rowconfigure(1, weight=1 if self.show_card_buttons else 0)

        main_frame = ttk.Frame(self)
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)
        main_frame.columnconfigure(2, weight=1)
        main_frame.columnconfigure(3, weight=2)
        main_frame.rowconfigure(0, weight=0)
        main_frame.rowconfigure(1, weight=1)

        deck_frame = ttk.Frame(main_frame)
        deck_frame.grid(row=0, column=0, columnspan=4, sticky="ew", padx=10, pady=(10, 0))
        deck_frame.columnconfigure(1, weight=1)

        ttk.Label(deck_frame, text=f"{self.mode_name} — Decks:").grid(row=0, column=0, sticky="w")
        deck_spin = ttk.Spinbox(
            deck_frame,
            from_=1,
            to=12,
            textvariable=self.decks_var,
            width=5,
            command=self._on_decks_changed,
        )
        deck_spin.grid(row=0, column=1, sticky="w")
        deck_spin.bind("<FocusOut>", lambda _event: self._on_decks_changed())
        deck_spin.bind("<Return>", lambda _event: self._on_decks_changed())

        column1 = ttk.Frame(main_frame)
        column1.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)
        column1.rowconfigure(0, weight=1)
        column1.rowconfigure(1, weight=1)

        reset_button = ttk.Button(column1, text="Reset Shoe", command=self.reset_shoe)
        reset_button.grid(row=0, column=0, sticky="nsew", pady=(0, 5))

        menu_button = ttk.Button(column1, text="Menu", command=self.master.show_mode_selection)
        menu_button.grid(row=1, column=0, sticky="nsew")

        column2 = ttk.Frame(main_frame)
        column2.grid(row=1, column=1, sticky="nsew", padx=5, pady=10)
        column2.rowconfigure(0, weight=1)
        column2.rowconfigure(1, weight=0)

        history_frame = ttk.Labelframe(column2, text="Previously Counted")
        history_frame.grid(row=0, column=0, sticky="nsew")
        history_frame.columnconfigure(0, weight=1)
        history_label = ttk.Label(
            history_frame,
            textvariable=self.history_var,
            anchor="w",
            justify="left",
            wraplength=1_000,
        )
        history_label.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        low_button = ttk.Button(column2, text="Low", command=self._handle_low)
        low_button.grid(row=1, column=0, sticky="ew", pady=(5, 0))

        column3 = ttk.Frame(main_frame)
        column3.grid(row=1, column=2, sticky="nsew", padx=5, pady=10)
        column3.rowconfigure(0, weight=1)
        column3.rowconfigure(1, weight=0)

        true_count_frame = ttk.Labelframe(column3, text="True Count")
        true_count_frame.grid(row=0, column=0, sticky="nsew")
        true_count_label = ttk.Label(
            true_count_frame,
            textvariable=self.true_count_var,
            anchor="center",
            justify="center",
        )
        true_count_label.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        undo_button = ttk.Button(column3, text="Undo", command=self.undo)
        undo_button.grid(row=1, column=0, sticky="ew", pady=(5, 0))

        column4 = ttk.Frame(main_frame)
        column4.grid(row=1, column=3, sticky="nsew", padx=(5, 10), pady=10)
        column4.rowconfigure(0, weight=1)
        column4.rowconfigure(1, weight=0)

        running_frame = ttk.Labelframe(column4, text="Running Count")
        running_frame.grid(row=0, column=0, sticky="nsew")
        running_label = ttk.Label(
            running_frame,
            textvariable=self.running_count_var,
            anchor="w",
            justify="left",
            wraplength=1_000,
        )
        running_label.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        high_button = ttk.Button(column4, text="Hi", command=self._handle_high)
        high_button.grid(row=1, column=0, sticky="ew", pady=(5, 0))

        if self.show_card_buttons:
            button_frame = ttk.Frame(self)
            button_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
            for index, (card, delta) in enumerate(self.card_values.items()):
                btn = ttk.Button(
                    button_frame,
                    text=card,
                    command=lambda c=card: self.register_card(c, self.card_values[c]),
                )
                btn.grid(row=0, column=index, padx=3, pady=3, sticky="ew")
                button_frame.columnconfigure(index, weight=1)

    def _handle_low(self):
        self.register_card("Low", self.low_delta)

    def _handle_high(self):
        self.register_card("Hi", self.high_delta)

    def register_card(self, label, delta):
        self.history.append((label, float(delta)))
        self.running_count += float(delta)
        self.cards_seen += 1
        self._update_display()

    def undo(self):
        if not self.history:
            return
        label, delta = self.history.pop()
        self.running_count -= delta
        self.cards_seen = max(self.cards_seen - 1, 0)
        self._update_display()

    def reset_shoe(self):
        self.history.clear()
        self.running_count = 0.0
        self.cards_seen = 0
        self._update_display()

    def _on_decks_changed(self):
        try:
            decks = int(self.decks_var.get())
        except (tk.TclError, ValueError):
            return
        decks = max(1, min(decks, 12))
        self.decks_var.set(decks)
        self.total_cards = decks * 52
        self._update_display()

    def _update_display(self):
        if self.history:
            entries = [
                f"{label}({delta:+.1f})" if not delta.is_integer() else f"{label}({int(delta):+d})"
                for label, delta in self.history
            ]
            history_text = "   ".join(entries)
        else:
            history_text = "No cards counted yet"
        self.history_var.set(history_text)

        running_text = f"Running Count: {self.running_count:+.2f}"
        self.running_count_var.set(running_text)

        remaining_cards = max(self.total_cards - self.cards_seen, 0)
        if remaining_cards == 0:
            true_count = self.running_count
        else:
            remaining_decks = remaining_cards / 52
            true_count = self.running_count / remaining_decks if remaining_decks else self.running_count
        self.true_count_var.set(f"True Count: {true_count:+.2f}")


class BlackjackCounterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Manual Blackjack Counter")
        self.geometry("960x540")
        self.minsize(800, 450)
        self.resizable(True, True)

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.current_frame = None
        self.show_main_menu()

    def _switch_frame(self, frame_cls, *args, **kwargs):
        if self.current_frame is not None:
            self.current_frame.destroy()
        frame = frame_cls(self.container, *args, **kwargs)
        frame.grid(row=0, column=0, sticky="nsew")
        self.current_frame = frame

    def show_main_menu(self):
        self._switch_frame(MainMenuFrame)

    def show_mode_selection(self):
        self._switch_frame(ModeSelectionFrame)

    def show_hilo(self):
        frame = HiLoFrame(self)
        self._set_current(frame)

    def show_wong_halves(self):
        frame = WongHalvesFrame(self)
        self._set_current(frame)

    def _set_current(self, frame):
        if self.current_frame is not None:
            self.current_frame.destroy()
        frame.grid(row=0, column=0, sticky="nsew")
        self.current_frame = frame


class MainMenuFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master.container)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        content = ttk.Frame(self)
        content.grid(row=0, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)

        title = ttk.Label(content, text="Manual Blackjack Counter", font=("TkDefaultFont", 20, "bold"))
        title.grid(row=0, column=0, pady=(60, 20))

        start_button = ttk.Button(content, text="New Game", command=self._start)
        start_button.grid(row=1, column=0)

    def _start(self):
        self.master.master.show_mode_selection()


class ModeSelectionFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master.container)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        content = ttk.Frame(self)
        content.grid(row=0, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)

        label = ttk.Label(content, text="Select Counting System", font=("TkDefaultFont", 16, "bold"))
        label.grid(row=0, column=0, pady=(60, 20))

        hilo_button = ttk.Button(content, text="Hi-Lo", command=self._open_hilo)
        hilo_button.grid(row=1, column=0, pady=5)

        wong_button = ttk.Button(content, text="Wong Halves", command=self._open_wong)
        wong_button.grid(row=2, column=0, pady=5)

        back_button = ttk.Button(content, text="Back", command=self._go_back)
        back_button.grid(row=3, column=0, pady=(30, 0))

    def _open_hilo(self):
        self.master.master.show_hilo()

    def _open_wong(self):
        self.master.master.show_wong_halves()

    def _go_back(self):
        self.master.master.show_main_menu()


class HiLoFrame(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.container)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.counter = CountingFrame(
            self,
            mode_name="Hi-Lo",
            low_delta=CARD_VALUES_HILO["Low"],
            high_delta=CARD_VALUES_HILO["High"],
        )
        self.counter.grid(row=0, column=0, sticky="nsew")

    def show_mode_selection(self):
        self.app.show_mode_selection()


class WongHalvesFrame(ttk.Frame):
    def __init__(self, app):
        super().__init__(app.container)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        ordered_cards = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
        card_values = {card: CARD_VALUES_WONG_HALVES[card] for card in ordered_cards}
        self.counter = CountingFrame(
            self,
            mode_name="Wong Halves",
            low_delta=0.5,
            high_delta=-1,
            card_values=card_values,
            show_card_buttons=True,
        )
        self.counter.grid(row=0, column=0, sticky="nsew")

    def show_mode_selection(self):
        self.app.show_mode_selection()


def main():
    app = BlackjackCounterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
