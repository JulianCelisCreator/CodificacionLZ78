"""
Modelo LZ78 - Implementación del algoritmo de compresión LZ78
"""


class LZ78Model:
    """Implementación del algoritmo de compresión LZ78"""

    def __init__(self):
        self.dictionary = {}
        self.encoded_data = []

    def compress(self, text):
        """
        Comprime el texto usando el algoritmo LZ78
        Retorna: tupla (diccionario, datos_codificados)
        """
        if not text:
            raise ValueError("El texto está vacío")

        self.dictionary = {"": 0}  # Diccionario con entrada vacía
        self.encoded_data = []
        dict_counter = 1

        current_string = ""

        for char in text:
            new_string = current_string + char

            if new_string in self.dictionary:
                current_string = new_string
            else:
                # Agregar al diccionario
                self.dictionary[new_string] = dict_counter
                dict_counter += 1

                # Codificar: (índice del prefijo, carácter nuevo)
                prefix_index = self.dictionary.get(current_string, 0)
                self.encoded_data.append((prefix_index, char))

                current_string = ""

        # Si queda algo en current_string
        if current_string:
            if len(current_string) > 1:
                prefix_index = self.dictionary.get(current_string[:-1], 0)
            else:
                prefix_index = 0
            self.encoded_data.append((prefix_index, current_string[-1]))

        return self.dictionary, self.encoded_data

    def decompress(self, dictionary, encoded_data):
        """
        Descomprime los datos usando el diccionario LZ78
        Retorna: texto original
        """
        if not encoded_data:
            raise ValueError("No hay datos para descomprimir")

        # Crear diccionario inverso (índice -> cadena)
        reverse_dict = {v: k for k, v in dictionary.items()}
        reverse_dict[0] = ""

        decoded_text = []

        for prefix_index, char in encoded_data:
            # Obtener el prefijo del diccionario inverso
            prefix = reverse_dict.get(prefix_index, "")
            decoded_text.append(prefix + char)

        return "".join(decoded_text)

    def get_dictionary_display(self):
        """Retorna el diccionario en formato legible para mostrar"""
        sorted_dict = sorted(self.dictionary.items(), key=lambda x: x[1])
        display = "\n".join([f"{idx}: '{string}'" for string, idx in sorted_dict if string != ""])
        return display
