import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys

from decoder import RussianSubstitutionCipher


def resource_path(relative_path):
    """Возвращает путь к ресурсу исходного или собранного приложения."""
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
    return str(base / relative_path)


class CipherApp:
    """Интерфейс ручной дешифровки методом простой замены."""

    def __init__(self, root):
        self.root = root
        self.root.title("Дешифровка текста методом простой замены")
        self.root.geometry("800x700")
        self.root.minsize(560, 540)
        self.set_icon()
        self.cipher = RussianSubstitutionCipher()
        self.substitutions = {}
        self.substitution_status = tk.StringVar(master=root)
        self.create_widgets()
        self.setup_bindings()
        self.update_display()

    def set_icon(self):
        icon_path = resource_path("public/icon.png")
        if Path(icon_path).is_file():
            try:
                self.app_icon = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(False, self.app_icon)
            except tk.TclError as error:
                print(f"Не удалось загрузить иконку: {error}", file=sys.stderr)

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=3)
        main_frame.grid_columnconfigure(0, weight=1)

        input_frame = ttk.LabelFrame(main_frame, text="Зашифрованный текст:", padding=5)
        input_frame.grid(row=0, column=0, sticky="nsew", pady=5)
        self.text_input = tk.Text(input_frame, height=5, width=1, wrap=tk.WORD)
        self.place_text(input_frame, self.text_input)

        output_frame = ttk.LabelFrame(main_frame, text="Текст для дешифровки:", padding=5)
        output_frame.grid(row=1, column=0, sticky="nsew", pady=5)
        self.text_output = tk.Text(output_frame, height=8, width=1, wrap=tk.NONE,
                                   font="TkFixedFont", state=tk.DISABLED)
        self.place_text(output_frame, self.text_output, horizontal=True)

        substitution_frame = ttk.LabelFrame(main_frame, text="Таблица замен:", padding=5)
        substitution_frame.grid(row=2, column=0, sticky="ew", pady=5)
        self.create_substitution_table(substitution_frame)

        actions = ttk.Frame(main_frame)
        actions.grid(row=3, column=0, sticky="ew", pady=(5, 0))
        self.reset_button = ttk.Button(actions, text="Сбросить подстановки", command=self.reset_substitutions)
        self.reset_button.pack(side=tk.LEFT, padx=(0, 5))
        self.copy_button = ttk.Button(actions, text="Копировать результат", command=self.copy_result)
        self.copy_button.pack(side=tk.LEFT)
        self.status_label = ttk.Label(main_frame, textvariable=self.substitution_status, anchor="w")
        self.status_label.grid(row=4, column=0, sticky="ew", pady=(5, 0))
        # Высота строки статуса постоянна, чтобы сообщения не сдвигали элементы.
        self.substitution_status.set(" ")

    def place_text(self, parent, widget, horizontal=False):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)
        widget.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(parent, orient="vertical", command=widget.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        widget.configure(yscrollcommand=vertical.set)
        if horizontal:
            scrollbar = ttk.Scrollbar(parent, orient="horizontal", command=widget.xview)
            scrollbar.grid(row=1, column=0, sticky="ew")
            widget.configure(xscrollcommand=scrollbar.set)

    def create_substitution_table(self, parent):
        self.substitution_entries = {}
        for column in range(5):
            parent.grid_columnconfigure(column, weight=1)
        for index, letter in enumerate(self.cipher.RUSSIAN_LETTERS):
            column, row = divmod(index, 6)
            frame = ttk.Frame(parent)
            frame.grid(row=row, column=column, pady=2, sticky="w")
            ttk.Label(frame, text=f"{letter} =", width=4).pack(side=tk.LEFT)
            entry = ttk.Entry(frame, width=3, font="TkFixedFont")
            entry.pack(side=tk.LEFT)
            validation = (parent.register(self.validate_substitution_input), '%P', letter)
            entry.configure(validate="key", validatecommand=validation)
            self.substitution_entries[letter] = entry

    def validate_substitution_input(self, new_value, encrypted_letter):
        if len(new_value) > 1:
            self.show_error("Введите только одну букву.")
            return False
        try:
            self.cipher.set_substitution(self.substitutions, encrypted_letter, new_value)
        except ValueError as error:
            self.show_error(str(error))
            return False
        self.clear_status()
        # Состояния полей меняются после завершения Tk-валидации.
        self.root.after_idle(self.update_display)
        return True

    def show_error(self, message):
        self.status_label.configure(foreground="#b02020")
        self.substitution_status.set(message)

    def clear_status(self):
        self.status_label.configure(foreground="")
        self.substitution_status.set("")

    def setup_bindings(self):
        self.text_input.edit_modified(False)
        self.text_input.bind('<<Modified>>', self.on_text_change)

    def on_text_change(self, event=None):
        if not self.text_input.edit_modified():
            return
        self.text_input.edit_modified(False)
        self.cipher.set_encrypted_text(self.text_input.get("1.0", "end-1c"))
        self.clear_status()
        self.update_display()

    def update_display(self):
        """Обновляет результат, не сбрасывая положение прокрутки."""
        x = self.text_output.xview()[0]
        y = self.text_output.yview()[0]
        self.text_output.config(state=tk.NORMAL)
        self.text_output.delete("1.0", tk.END)
        if self.cipher.encrypted_text:
            self.text_output.insert("1.0", self.cipher.get_decrypted_display(self.substitutions))
        self.text_output.config(state=tk.DISABLED)
        self.text_output.xview_moveto(x)
        self.text_output.yview_moveto(y)
        self.update_substitution_entries_state()
        self.reset_button.configure(state=tk.NORMAL if self.substitutions else tk.DISABLED)
        self.copy_button.configure(state=tk.NORMAL if self.cipher.encrypted_text else tk.DISABLED)

    def update_substitution_entries_state(self):
        encrypted_letters = self.cipher.get_encrypted_letters()
        for letter, entry in self.substitution_entries.items():
            entry.config(state=tk.NORMAL if letter in encrypted_letters else tk.DISABLED)

    def reset_substitutions(self):
        """Очищает ключ и поля, включая временно отключённые."""
        self.substitutions.clear()
        for entry in self.substitution_entries.values():
            entry.configure(validate="none", state=tk.NORMAL)
            entry.delete(0, tk.END)
            entry.configure(validate="key")
        self.clear_status()
        self.update_display()

    def copy_result(self):
        """Копирует только строки результата дешифрования."""
        if not self.cipher.encrypted_text:
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.cipher.get_decrypted_text(self.substitutions))
        except tk.TclError as error:
            self.show_error(f"Не удалось скопировать текст: {error}")
            return
        self.clear_status()
        self.substitution_status.set("Результат скопирован.")
