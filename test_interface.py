import tkinter as tk

import pytest

from interface import CipherApp


@pytest.fixture
def root():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f'Недоступен графический дисплей: {error}')
    try:
        yield root
    finally:
        root.destroy()


@pytest.fixture
def app(root):
    application = CipherApp(root)
    root.update()
    return application


def test_text_modifications(app):
    assert all(entry.instate(['disabled']) for entry in app.substitution_entries.values())
    original = '  абв\n гд  '
    app.text_input.insert('1.0', original)
    app.root.update()
    assert app.text_input.get('1.0', 'end-1c') == original
    assert app.cipher.encrypted_text == 'АБВГД'
    assert app.text_output.get('1.0', 'end-1c') == '_____\nАБВГД'
    assert app.substitution_entries['А'].instate(['!disabled'])
    assert app.substitution_entries['Я'].instate(['disabled'])
    app.text_input.delete('1.0', tk.END)
    app.root.update()
    assert app.cipher.encrypted_text == ''
    assert app.text_output.get('1.0', 'end-1c') == ''
    assert all(entry.instate(['disabled']) for entry in app.substitution_entries.values())


def test_entry_validation(app):
    app.text_input.insert('1.0', 'АБ')
    app.root.update()
    first = app.substitution_entries['А']
    second = app.substitution_entries['Б']
    first.insert(0, 'о')
    second.insert(0, 'О')
    app.root.update()
    assert first.get() == 'о'
    assert second.get() == ''
    assert app.substitutions == {'А': 'О'}
    assert 'уже назначена' in app.substitution_status.get()
    assert app.text_output.get('1.0', 'end-1c') == 'О_\n Б'
    first.delete(0, tk.END)
    second.insert(0, 'О')
    app.root.update()
    assert app.substitutions == {'Б': 'О'}
    assert app.substitution_status.get() == ''
    assert app.text_output.get('1.0', 'end-1c') == '_О\nА '
    app.text_input.delete('1.0', tk.END)
    app.text_input.insert('1.0', 'А')
    app.root.update()
    assert second.instate(['disabled'])
    assert second.get() == 'О'
    assert app.substitutions == {'Б': 'О'}


def test_clipboard_paste(app):
    app.root.clipboard_clear()
    app.root.clipboard_append('АБВГД ЕЖЗИК')
    app.text_input.event_generate('<<Paste>>')
    app.root.update()
    assert app.cipher.encrypted_text == 'АБВГДЕЖЗИК'
    assert app.text_output.get('1.0', 'end-1c') == '_____ _____\nАБВГД ЕЖЗИК'


def test_reset_substitutions(app):
    app.text_input.insert('1.0', 'АБ')
    app.root.update()
    app.substitution_entries['А'].insert(0, 'О')
    app.substitution_entries['Б'].insert(0, 'Е')
    app.root.update()
    app.text_input.delete('1.0', tk.END)
    app.text_input.insert('1.0', 'А')
    app.root.update()
    assert app.substitution_entries['Б'].instate(['disabled'])
    app.reset_button.invoke()
    app.root.update()
    assert app.substitutions == {}
    assert all(not entry.get() for entry in app.substitution_entries.values())
    assert app.substitution_entries['Б'].instate(['disabled'])
    assert app.text_input.get('1.0', 'end-1c') == 'А'
    assert app.text_output.get('1.0', 'end-1c') == '_\nА'
    assert app.reset_button.instate(['disabled'])
    app.substitution_entries['А'].insert(0, 'Е')
    app.root.update()
    assert app.substitutions == {'А': 'Е'}


def test_copy_result(app):
    assert app.copy_button.instate(['disabled'])
    app.text_input.insert('1.0', 'АБВГД ЕЖЗИК')
    app.root.update()
    app.substitution_entries['А'].insert(0, 'О')
    app.root.update()
    app.copy_button.invoke()
    assert app.root.clipboard_get() == 'О____ _____'
    assert app.substitution_status.get() == 'Результат скопирован.'
    assert app.text_output.get('1.0', 'end-1c') == 'О____ _____\n БВГД ЕЖЗИК'


def test_resource_path(monkeypatch, tmp_path):
    from pathlib import Path
    import sys
    from interface import resource_path

    monkeypatch.chdir(tmp_path)
    assert Path(resource_path('public/icon.png')) == Path(__file__).resolve().parent / 'public/icon.png'
    monkeypatch.setattr(sys, '_MEIPASS', str(tmp_path), raising=False)
    assert Path(resource_path('public/icon.png')) == tmp_path / 'public/icon.png'


def test_resize_and_scroll(app):
    app.root.geometry('560x540')
    app.text_input.insert('1.0', 'А' * 1023)
    app.root.update()
    assert app.root.resizable() == (1, 1)
    assert app.text_input.cget('yscrollcommand')
    assert app.text_output.cget('yscrollcommand')
    assert app.text_output.cget('xscrollcommand')
    app.text_output.yview_moveto(0.5)
    app.root.update()
    before = app.text_output.yview()[0]
    assert before > 0
    app.substitution_entries['А'].insert(0, 'О')
    app.root.update()
    assert app.text_output.yview()[0] == pytest.approx(before, abs=0.05)


def test_invalid_entry_preserves_key(app):
    app.text_input.insert('1.0', 'АБ')
    app.root.update()
    entry = app.substitution_entries['А']
    entry.insert(0, 'ОЕ')
    assert entry.get() == ''
    assert 'одну букву' in app.substitution_status.get()
    entry.insert(0, 'Ё')
    assert entry.get() == ''
    assert app.substitutions == {}
    entry.insert(0, 'О')
    app.root.update()
    entry.insert(1, 'Е')
    assert entry.get() == 'О'
    assert app.substitutions == {'А': 'О'}
    assert app.text_output.get('1.0', 'end-1c') == 'О_\n Б'


def test_substitution_restored_when_letter_returns(app):
    app.text_input.insert('1.0', 'АБ')
    app.root.update()
    entry = app.substitution_entries['Б']
    entry.insert(0, 'Е')
    app.root.update()
    app.text_input.delete('1.0', tk.END)
    app.text_input.insert('1.0', 'А')
    app.root.update()
    assert entry.instate(['disabled'])
    app.text_input.insert(tk.END, 'Б')
    app.root.update()
    assert entry.instate(['!disabled'])
    assert entry.get() == 'Е'
    assert app.text_output.get('1.0', 'end-1c') == '_Е\nА '


def test_icon_loading(app, tmp_path, monkeypatch, capsys):
    import interface

    icon_path = tmp_path / 'icon.png'
    icon = tk.PhotoImage(master=app.root, width=2, height=2)
    icon.put('#345678', to=(0, 0, 2, 2))
    icon.write(str(icon_path), format='png')
    monkeypatch.setattr(interface, 'resource_path', lambda path: str(icon_path))
    app.set_icon()
    assert app.app_icon.width() == 2
    assert app.app_icon.height() == 2
    previous = app.app_icon
    icon_path.write_bytes(b'not a PNG')
    app.set_icon()
    assert app.app_icon is previous
    assert 'Не удалось загрузить иконку' in capsys.readouterr().err


def test_application_entry_point(root, monkeypatch):
    import runpy
    from pathlib import Path

    # Реальное окно закрывается после запуска цикла событий.
    opened = []

    def close_window():
        opened.append(root.title())
        root.quit()

    monkeypatch.setattr(tk, 'Tk', lambda: root)
    root.after_idle(close_window)
    runpy.run_path(str(Path(__file__).with_name('main.py')), run_name='__main__')
    assert opened == ['Дешифровка текста методом простой замены']
