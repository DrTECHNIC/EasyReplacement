class RussianSubstitutionCipher:
    """Ручное дешифрование с русским алфавитом без Ё, Й и Ъ."""

    def __init__(self):
        self.RUSSIAN_LETTERS = list('АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЫЬЭЮЯ')
        self.encrypted_text = ''

    def set_encrypted_text(self, text):
        """Убирает исходные разделители; приводит поддерживаемые буквы к верхнему регистру."""
        self.encrypted_text = ''.join(
            char.upper() if char.upper() in self.RUSSIAN_LETTERS else char
            for char in text if not char.isspace()
        )

    def set_substitution(self, substitutions, encrypted, decrypted):
        """Изменяет подстановку, не допуская конфликтов. Пустое значение удаляет её."""
        encrypted = encrypted.upper()
        decrypted = decrypted.upper()
        if encrypted not in self.RUSSIAN_LETTERS:
            raise ValueError('Недопустимая зашифрованная буква.')
        if not decrypted:
            substitutions.pop(encrypted, None)
            return
        if decrypted not in self.RUSSIAN_LETTERS:
            raise ValueError('Введите одну букву русского алфавита без Ё, Й и Ъ.')
        for letter, value in substitutions.items():
            if letter != encrypted and value == decrypted:
                raise ValueError(f'Буква {decrypted} уже назначена для {letter}.')
        substitutions[encrypted] = decrypted

    def get_text_lines(self):
        return [self.encrypted_text[i:i + 75] for i in range(0, len(self.encrypted_text), 75)]

    def get_char_groups(self, line):
        return [line[i:i + 5] for i in range(0, len(line), 5)]

    def get_decrypted_char(self, char, substitutions):
        letter = char.upper()
        if letter not in self.RUSSIAN_LETTERS:
            return char
        return substitutions.get(letter, '_')

    def get_original_char(self, char, substitutions):
        return ' ' if char.upper() in substitutions else char

    def get_encrypted_letters(self):
        return sorted(set(self.encrypted_text).intersection(self.RUSSIAN_LETTERS))

    def get_decrypted_text(self, substitutions):
        """Возвращает результат с группировкой, без вспомогательных строк."""
        return "\n".join(
            " ".join("".join(self.get_decrypted_char(char, substitutions) for char in group)
                     for group in self.get_char_groups(line))
            for line in self.get_text_lines()
        )

    def get_decrypted_display(self, substitutions):
        """Формирует пары строк с результатом дешифрования и ещё не заменёнными символами."""
        lines = self.get_text_lines()
        if not lines:
            return "Введите зашифрованный текст для отображения"
        result = []
        for line in lines:
            groups = self.get_char_groups(line)
            decrypted_line = [''.join(self.get_decrypted_char(char, substitutions) for char in group)
                              for group in groups]
            original_line = [''.join(self.get_original_char(char, substitutions) for char in group)
                             for group in groups]
            result.extend((' '.join(decrypted_line), ' '.join(original_line)))
        return '\n'.join(result)
