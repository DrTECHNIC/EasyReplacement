from pathlib import Path

import pytest

from decoder import RussianSubstitutionCipher


@pytest.fixture
def cipher():
    return RussianSubstitutionCipher()


def test_formatting(cipher):
    cipher.set_encrypted_text(' абвгд \r\nеЖзик\t')
    assert cipher.encrypted_text == 'АБВГДЕЖЗИК'
    assert cipher.get_decrypted_display({'А': 'О'}) == 'О____ _____\n БВГД ЕЖЗИК'


def test_line_boundaries(cipher):
    cipher.set_encrypted_text('А' * 76)
    lines = cipher.get_decrypted_display({}).split('\n')
    assert lines == [' '.join(['_____'] * 15), ' '.join(['ААААА'] * 15), '_', 'А']


def test_empty(cipher):
    cipher.set_encrypted_text(' \n\t')
    assert cipher.get_text_lines() == []
    assert cipher.get_encrypted_letters() == []
    assert cipher.get_decrypted_display({}) == 'Введите зашифрованный текст для отображения'


def test_unsupported_characters(cipher):
    cipher.set_encrypted_text('а, 9ёßйъ!')
    assert cipher.encrypted_text == 'А,9ёßйъ!'
    assert cipher.get_encrypted_letters() == ['А']
    assert cipher.get_decrypted_display({'А': 'Б'}) == 'Б,9ёß йъ!\n ,9ёß йъ!'


def test_substitution_conflict(cipher):
    substitutions = {}
    cipher.set_substitution(substitutions, 'а', 'о')
    cipher.set_substitution(substitutions, 'А', 'О')
    with pytest.raises(ValueError, match='уже назначена'):
        cipher.set_substitution(substitutions, 'Б', 'о')
    assert substitutions == {'А': 'О'}
    cipher.set_substitution(substitutions, 'А', '')
    cipher.set_substitution(substitutions, 'Б', 'О')
    assert substitutions == {'Б': 'О'}


@pytest.mark.parametrize('value', ['Ё', 'Й', 'Ъ', 'X', 'АБ', '1'])
def test_invalid_substitution(cipher, value):
    substitutions = {'А': 'О'}
    with pytest.raises(ValueError):
        cipher.set_substitution(substitutions, 'А', value)
    assert substitutions == {'А': 'О'}


def test_invalid_source_letter(cipher):
    with pytest.raises(ValueError):
        cipher.set_substitution({}, 'Ё', 'А')


def test_assignment_files(cipher):
    root = Path(__file__).resolve().parent
    cipher.set_encrypted_text((root / 'Задание.txt').read_text(encoding='utf-8'))
    formatted = cipher.get_decrypted_display({'У': 'А'})
    assert len(cipher.encrypted_text) == 1023
    assert len(cipher.get_encrypted_letters()) == 30
    assert len(formatted.split('\n')) == 28
    cipher.set_encrypted_text((root / 'Задание без пробелов.txt').read_text(encoding='utf-8'))
    assert cipher.get_decrypted_display({'У': 'А'}) == formatted


def test_decrypted_text(cipher):
    cipher.set_encrypted_text('АБВГД ЕЖЗИК\n' + 'А' * 66)
    assert cipher.get_decrypted_text({'А': 'О'}) == (
        'О____ _____ ' + ' '.join(['ООООО'] * 13) + '\nО'
    )
    cipher.set_encrypted_text('')
    assert cipher.get_decrypted_text({}) == ''


def test_complete_key(cipher):
    alphabet = ''.join(cipher.RUSSIAN_LETTERS)
    substitutions = {}
    for encrypted, decrypted in zip(alphabet, alphabet[::-1]):
        cipher.set_substitution(substitutions, encrypted, decrypted)
    cipher.set_encrypted_text(alphabet)
    assert cipher.get_decrypted_text(substitutions).replace(' ', '') == alphabet[::-1]
    assert len(set(substitutions.values())) == 30
    assert not cipher.get_decrypted_display(substitutions).split('\n')[1].strip()
