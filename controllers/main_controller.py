"""
Controlador principal - Maneja la lógica de control entre modelo y vista
"""

import os
from tkinter import filedialog, messagebox
from models.lz78_model import LZ78Model
from models.file_handler import FileHandler


class MainController:
    """Controlador principal de la aplicación LZ78"""

    def __init__(self, view):
        self.view = view
        self.model = LZ78Model()
        self.file_handler = FileHandler()

        # Estado de la aplicación
        self.current_file_path = None
        self.original_text = ""
        self.compressed_data = None
        self.original_file_type = 'txt'
        self.original_file_size = 0

        # Conectar vista con controlador
        self.view.set_controller(self)

    def load_file(self):
        """Carga un archivo de texto, Excel o Word para comprimir"""
        try:
            filetypes = [("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]

            if self.file_handler.is_excel_available():
                filetypes.insert(1, ("Archivos Excel", "*.xlsx"))
            if self.file_handler.is_word_available():
                filetypes.insert(1, ("Archivos Word", "*.docx"))

            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo", filetypes=filetypes
            )

            if not file_path:
                return

            # Leer el archivo
            try:
                content = self.file_handler.read_file(file_path)
            except (FileNotFoundError, ValueError, ImportError) as e:
                messagebox.showerror("Error", str(e))
                return
            except Exception as e:
                messagebox.showerror("Error en lectura", f"No se puede leer el archivo.\n{str(e)}")
                return

            # Validar que el archivo no está vacío
            if not content or content.strip() == "":
                messagebox.showerror(
                    "Archivo vacío",
                    "El archivo está vacío o no contiene texto.\n"
                    "Por favor, seleccione un archivo con contenido."
                )
                return

            self.current_file_path = file_path
            self.original_text = content

            # Guardar información del archivo
            file_ext = os.path.splitext(file_path)[1].lower()
            self.original_file_type = file_ext[1:]
            self.original_file_size = os.path.getsize(file_path)

            # Mostrar el texto en la interfaz
            self.view.original_text_widget.delete(1.0, 'end')
            preview_text = content[:5000]
            if len(content) > 5000:
                preview_text += "\n\n... (contenido truncado para visualización)"
            self.view.original_text_widget.insert(1.0, preview_text)

            # Actualizar estadísticas
            self.view.original_size_label.config(text=f"{self.original_file_size} bytes")

            type_names = {'.txt': 'Texto', '.docx': 'Word', '.xlsx': 'Excel'}
            file_type = type_names.get(file_ext, 'Archivo')
            messagebox.showinfo(
                "Éxito",
                f"Archivo {file_type} cargado correctamente:\n"
                f"{os.path.basename(file_path)}\n\n"
                f"Tamaño del archivo: {self.original_file_size} bytes\n"
                f"Caracteres extraídos: {len(content)}"
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al cargar el archivo:\n{str(e)}")

    def compress_file(self):
        """Comprime el texto cargado usando LZ78"""
        try:
            if not self.original_text:
                messagebox.showwarning("Advertencia", "Primero debe cargar un archivo")
                return

            # Realizar compresión
            dictionary, encoded_data = self.model.compress(self.original_text)
            self.compressed_data = {
                'dictionary': dictionary,
                'encoded_data': encoded_data,
                'original_size': self.original_file_size,
                'file_type': self.original_file_type
            }

            # Mostrar diccionario
            dict_display = self.model.get_dictionary_display()
            self.view.dictionary_widget.delete(1.0, 'end')
            total_entries = len(dictionary) - 1
            self.view.dictionary_widget.insert(
                1.0, f"Total de entradas: {total_entries}\n\n{dict_display}"
            )

            # Calcular estadísticas
            compressed_size = self._calculate_compressed_size(encoded_data)
            original_size = self.original_file_size
            ratio = (original_size - compressed_size) / original_size * 100
            compression_ratio = ratio if original_size > 0 else 0

            self.view.compressed_size_label.config(text=f"{compressed_size} bytes")
            self.view.compression_ratio_label.config(text=f"{compression_ratio:.2f}%")

            # Mostrar mensaje
            if compression_ratio > 0:
                ratio_msg = f"Compresión: {compression_ratio:.2f}%"
            else:
                ratio_msg = "El archivo aumentó de tamaño (no comprimible)"

            num_entries = len(dictionary) - 1
            num_pairs = len(encoded_data)
            messagebox.showinfo(
                "Éxito",
                f"Archivo comprimido correctamente\n\n"
                f"Entradas en el diccionario: {num_entries}\n"
                f"Datos codificados: {num_pairs} pares\n"
                f"{ratio_msg}"
            )

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al comprimir el archivo:\n{str(e)}")

    def _calculate_compressed_size(self, encoded_data):
        """Calcula el tamaño del archivo comprimido"""
        size = len(encoded_data) * 3  # 2 bytes índice + 1 byte char
        size += 4  # Tamaño para almacenar longitud de datos
        return size

    def save_compressed_file(self):
        """Guarda el archivo comprimido en formato .lz78"""
        try:
            if not self.compressed_data:
                messagebox.showwarning("Advertencia", "Primero debe comprimir un archivo")
                return

            file_path = filedialog.asksaveasfilename(
                title="Guardar archivo comprimido",
                defaultextension=".lz78",
                filetypes=[("Archivos LZ78", "*.lz78"), ("Todos los archivos", "*.*")]
            )

            if not file_path:
                return

            try:
                self.file_handler.save_compressed_binary(
                    file_path,
                    self.compressed_data['dictionary'],
                    self.compressed_data['encoded_data'],
                    self.compressed_data['original_size'],
                    self.compressed_data.get('file_type', 'txt')
                )

                # Obtener tamaño real del archivo guardado
                actual_size = os.path.getsize(file_path)
                original_size = self.compressed_data['original_size']
                ratio = (original_size - actual_size) / original_size * 100
                ratio = ratio if original_size > 0 else 0

                self.view.compressed_size_label.config(text=f"{actual_size} bytes")
                self.view.compression_ratio_label.config(text=f"{ratio:.2f}%")

                fname = os.path.basename(file_path)
                messagebox.showinfo(
                    "Éxito",
                    f"Archivo comprimido guardado correctamente:\n{fname}\n\n"
                    f"Tamaño original: {original_size} bytes\n"
                    f"Tamaño comprimido: {actual_size} bytes\n"
                    f"Ratio: {ratio:.2f}%"
                )
            except Exception as e:
                msg = f"No se pudo guardar el archivo:\n{str(e)}"
                messagebox.showerror("Error en lectura/escritura", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el archivo comprimido:\n{str(e)}")

    def load_compressed_file(self):
        """Carga un archivo comprimido .lz78"""
        try:
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo comprimido",
                filetypes=[("Archivos LZ78", "*.lz78"), ("Todos los archivos", "*.*")]
            )

            if not file_path:
                return

            if not file_path.endswith('.lz78'):
                messagebox.showwarning("Formato incorrecto", "El archivo debe tener extensión .lz78")
                return

            if not os.path.exists(file_path):
                messagebox.showerror("Error", "El archivo no existe")
                return

            try:
                result = self.file_handler.load_compressed_binary(file_path)
                dictionary, encoded_data, original_size, file_type = result

                self.compressed_data = {
                    'dictionary': dictionary,
                    'encoded_data': encoded_data,
                    'original_size': original_size,
                    'file_type': file_type
                }

                self.original_file_type = file_type

            except ValueError as e:
                messagebox.showerror("Archivo incompatible", str(e))
                return
            except Exception as e:
                msg = f"Error al leer el archivo:\n{str(e)}"
                messagebox.showerror("Error en lectura/escritura", msg)
                return

            if not self.compressed_data['encoded_data']:
                messagebox.showerror("Archivo vacío", "El archivo comprimido no contiene datos")
                return

            # Mostrar diccionario
            dictionary = self.compressed_data['dictionary']
            sorted_dict = sorted(dictionary.items(), key=lambda x: x[1])
            dict_list = [f"{idx}: '{string}'" for string, idx in sorted_dict if string != ""]
            dict_display = "\n".join(dict_list)

            self.view.loaded_dict_widget.delete(1.0, 'end')
            total_entries = len(dictionary) - 1
            self.view.loaded_dict_widget.insert(
                1.0, f"Total de entradas: {total_entries}\n\n{dict_display}"
            )

            # Actualizar estadísticas
            actual_size = os.path.getsize(file_path)
            original_size = self.compressed_data['original_size']

            self.view.original_size_label.config(text=f"{original_size} bytes")
            self.view.compressed_size_label.config(text=f"{actual_size} bytes")

            ratio = (original_size - actual_size) / original_size * 100
            compression_ratio = ratio if original_size > 0 else 0
            self.view.compression_ratio_label.config(text=f"{compression_ratio:.2f}%")

            type_names = {'txt': 'Texto', 'docx': 'Word', 'xlsx': 'Excel'}
            type_name = type_names.get(file_type, 'Desconocido')
            fname = os.path.basename(file_path)

            messagebox.showinfo(
                "Éxito",
                f"Archivo comprimido cargado correctamente:\n{fname}\n\n"
                f"Tipo de archivo original: {type_name} (.{file_type})\n"
                f"Tamaño original: {original_size} bytes\n"
                f"Tamaño comprimido: {actual_size} bytes\n"
                f"Ratio: {compression_ratio:.2f}%"
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al cargar el archivo:\n{str(e)}")

    def decompress_file(self):
        """Descomprime el archivo cargado"""
        try:
            if not self.compressed_data:
                messagebox.showwarning("Advertencia", "Primero debe cargar un archivo comprimido")
                return

            encoded_data = [tuple(item) for item in self.compressed_data['encoded_data']]
            dictionary = self.compressed_data['dictionary']

            # Descomprimir
            decompressed_text = self.model.decompress(dictionary, encoded_data)

            # Mostrar texto descomprimido
            self.view.decompressed_text_widget.delete(1.0, 'end')
            self.view.decompressed_text_widget.insert(1.0, decompressed_text)

            self.original_text = decompressed_text

            messagebox.showinfo("Éxito", "Archivo descomprimido correctamente")

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al descomprimir el archivo:\n{str(e)}")

    def save_decompressed_file(self):
        """Guarda el archivo descomprimido"""
        try:
            text = self.view.decompressed_text_widget.get(1.0, 'end').strip()

            if not text:
                messagebox.showwarning("Advertencia", "No hay texto descomprimido para guardar")
                return

            file_type = self.original_file_type
            type_names = {'txt': 'Texto', 'docx': 'Word', 'xlsx': 'Excel'}

            # Para Word y Excel, preguntar si desea guardar como texto
            save_as_text = False
            if file_type in ['docx', 'xlsx']:
                result = messagebox.askyesnocancel(
                    "Formato de guardado",
                    f"El archivo original era {type_names[file_type]}.\n\n"
                    "¿Desea guardar como archivo de texto (.txt)?\n\n"
                    f"• SÍ: Guardar como .txt (tamaño más pequeño, sin formato)\n"
                    f"• NO: Guardar como .{file_type} (puede ser más grande)\n"
                    "• Cancelar: No guardar"
                )

                if result is None:
                    return
                save_as_text = result

            # Configurar diálogo
            if save_as_text or file_type == 'txt':
                default_ext = '.txt'
                type_name = 'Texto'
                filetypes = [("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
            elif file_type == 'docx':
                default_ext = '.docx'
                type_name = 'Word'
                filetypes = [("Archivos Word", "*.docx"), ("Todos los archivos", "*.*")]
            elif file_type == 'xlsx':
                default_ext = '.xlsx'
                type_name = 'Excel'
                filetypes = [("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
            else:
                default_ext = '.txt'
                type_name = 'Texto'
                filetypes = [("Todos los archivos", "*.*")]

            file_path = filedialog.asksaveasfilename(
                title=f"Guardar archivo {type_name} descomprimido",
                defaultextension=default_ext,
                filetypes=filetypes
            )

            if not file_path:
                return

            try:
                if save_as_text or file_type == 'txt':
                    self.file_handler.write_text_file(file_path, text)
                elif file_type == 'docx':
                    self.file_handler.write_word_file(file_path, text)
                elif file_type == 'xlsx':
                    self.file_handler.write_excel_file(file_path, text)
                else:
                    self.file_handler.write_text_file(file_path, text)

                fname = os.path.basename(file_path)
                messagebox.showinfo("Éxito", f"Archivo {type_name} descomprimido guardado correctamente:\n{fname}")

            except Exception as e:
                msg = f"No se pudo guardar el archivo:\n{str(e)}"
                messagebox.showerror("Error en lectura/escritura", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el archivo descomprimido:\n{str(e)}")
