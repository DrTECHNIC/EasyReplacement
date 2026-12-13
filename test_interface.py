import tkinter as tk

import pytest

from interface import CipherApp


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f'Недоступен графический дисплей: {error}')
    try:
        application = CipherApp(root)
        root.update()
        yield application
    finally:
        root.destroy()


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
