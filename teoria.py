import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import pickle
import struct
from pathlib import Path

# Importar bibliotecas para Excel y Word
try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

try:
    import docx
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False


class LZ78Compressor:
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
        return "\n".join([f"{idx}: '{string}'" for string, idx in sorted_dict if string != ""])


class LZ78Application:
    """Aplicación con interfaz gráfica para compresión LZ78"""

    def __init__(self, root):
        self.root = root
        self.root.title("Compresor LZ78 - Archivos de Texto")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        self.compressor = LZ78Compressor()
        self.current_file_path = None
        self.original_text = ""
        self.compressed_data = None
        self.original_file_type = 'txt'  # Tipo de archivo original
        self.original_file_size = 0  # Tamaño del archivo original en disco

        self.setup_ui()

    def save_to_binary(self, filepath, dictionary, encoded_data, original_size, file_type='txt'):
        """Guarda los datos comprimidos en formato binario eficiente"""
        with open(filepath, 'wb') as f:
            # Escribir marca de formato
            f.write(b'LZ78')

            # Escribir tipo de archivo original (1 byte)
            type_map = {'txt': 0, 'docx': 1, 'xlsx': 2}
            f.write(struct.pack('B', type_map.get(file_type, 0)))

            # Escribir tamaño original
            f.write(struct.pack('I', original_size))

            # Escribir número de entradas codificadas
            f.write(struct.pack('I', len(encoded_data)))

            # Escribir datos codificados
            for index, char in encoded_data:
                f.write(struct.pack('H', index))  # 2 bytes para índice
                f.write(char.encode('utf-8'))  # 1-4 bytes por carácter UTF-8

    def load_from_binary(self, filepath):
        """Carga datos comprimidos desde formato binario"""
        with open(filepath, 'rb') as f:
            # Leer y verificar marca
            magic = f.read(4)
            if magic != b'LZ78':
                raise ValueError("Formato de archivo inválido")

            # Leer tipo de archivo original (1 byte)
            file_type_byte = f.read(1)
            if len(file_type_byte) == 1:
                type_code = struct.unpack('B', file_type_byte)[0]
                type_map = {0: 'txt', 1: 'docx', 2: 'xlsx'}
                file_type = type_map.get(type_code, 'txt')
            else:
                file_type = 'txt'

            # Leer tamaño original
            original_size = struct.unpack('I', f.read(4))[0]

            # Leer número de entradas
            num_entries = struct.unpack('I', f.read(4))[0]

            # Leer datos codificados
            encoded_data = []
            for _ in range(num_entries):
                index = struct.unpack('H', f.read(2))[0]
                # Leer carácter (hasta 4 bytes para UTF-8)
                char_bytes = f.read(1)
                # Manejar caracteres multibyte
                while True:
                    try:
                        char = char_bytes.decode('utf-8')
                        break
                    except UnicodeDecodeError:
                        char_bytes += f.read(1)
                        if len(char_bytes) > 4:
                            raise ValueError("Error al decodificar carácter")
                encoded_data.append((index, char))

            # Reconstruir diccionario
            dictionary = {"": 0}
            dict_counter = 1
            for index, char in encoded_data:
                # Reconstruir la entrada del diccionario
                if index == 0:
                    new_entry = char
                else:
                    # Encontrar la entrada correspondiente al índice
                    prefix = ""
                    for key, val in dictionary.items():
                        if val == index:
                            prefix = key
                            break
                    new_entry = prefix + char
                dictionary[new_entry] = dict_counter
                dict_counter += 1

            return dictionary, encoded_data, original_size, file_type
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        
        # Frame principal con pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña de Compresión
        self.compression_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.compression_frame, text="Compresión")
        self.setup_compression_tab()
        
        # Pestaña de Descompresión
        self.decompression_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.decompression_frame, text="Descompresión")
        self.setup_decompression_tab()
        
        # Frame de estadísticas (parte inferior)
        self.stats_frame = ttk.LabelFrame(self.root, text="Estadísticas de Rendimiento", padding=10)
        self.stats_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.setup_stats_frame()
    
    def setup_compression_tab(self):
        """Configura la pestaña de compresión"""
        
        # Frame de botones superiores
        btn_frame = ttk.Frame(self.compression_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="📁 Cargar Archivo (TXT/DOCX/XLSX)",
                   command=self.load_text_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗜️ Comprimir",
                   command=self.compress_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Guardar Comprimido",
                   command=self.save_compressed_file).pack(side=tk.LEFT, padx=5)
        
        # Frame para el texto original
        text_frame = ttk.LabelFrame(self.compression_frame, text="Texto Original", padding=10)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.original_text_widget = scrolledtext.ScrolledText(text_frame, height=10, wrap=tk.WORD)
        self.original_text_widget.pack(fill=tk.BOTH, expand=True)
        
        # Frame para el diccionario
        dict_frame = ttk.LabelFrame(self.compression_frame, text="Diccionario Generado (LZ78)", padding=10)
        dict_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.dictionary_widget = scrolledtext.ScrolledText(dict_frame, height=8, wrap=tk.WORD)
        self.dictionary_widget.pack(fill=tk.BOTH, expand=True)
    
    def setup_decompression_tab(self):
        """Configura la pestaña de descompresión"""
        
        # Frame de botones superiores
        btn_frame = ttk.Frame(self.decompression_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(btn_frame, text="📁 Cargar Archivo Comprimido (.lz78)", 
                   command=self.load_compressed_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📂 Descomprimir", 
                   command=self.decompress_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Guardar Descomprimido", 
                   command=self.save_decompressed_file).pack(side=tk.LEFT, padx=5)
        
        # Frame para el diccionario cargado
        dict_frame = ttk.LabelFrame(self.decompression_frame, text="Estructura Interna - Diccionario", padding=10)
        dict_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.loaded_dict_widget = scrolledtext.ScrolledText(dict_frame, height=8, wrap=tk.WORD)
        self.loaded_dict_widget.pack(fill=tk.BOTH, expand=True)
        
        # Frame para el texto descomprimido
        text_frame = ttk.LabelFrame(self.decompression_frame, text="Texto Descomprimido", padding=10)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.decompressed_text_widget = scrolledtext.ScrolledText(text_frame, height=10, wrap=tk.WORD)
        self.decompressed_text_widget.pack(fill=tk.BOTH, expand=True)
    
    def setup_stats_frame(self):
        """Configura el frame de estadísticas"""
        
        stats_grid = ttk.Frame(self.stats_frame)
        stats_grid.pack(fill=tk.X)
        
        # Etiquetas de estadísticas
        ttk.Label(stats_grid, text="Tamaño Original:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.original_size_label = ttk.Label(stats_grid, text="0 bytes", foreground="blue")
        self.original_size_label.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Tamaño Comprimido:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.compressed_size_label = ttk.Label(stats_grid, text="0 bytes", foreground="blue")
        self.compressed_size_label.grid(row=0, column=3, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Porcentaje de Compresión:").grid(row=0, column=4, sticky=tk.W, padx=5)
        self.compression_ratio_label = ttk.Label(stats_grid, text="0%", foreground="green", font=("Arial", 10, "bold"))
        self.compression_ratio_label.grid(row=0, column=5, sticky=tk.W, padx=5)
    
    def load_text_file(self):
        """Carga un archivo de texto, Excel o Word para comprimir"""
        try:
            filetypes = [
                ("Archivos de texto", "*.txt"),
                ("Todos los archivos", "*.*")
            ]
            
            if EXCEL_AVAILABLE:
                filetypes.insert(1, ("Archivos Excel", "*.xlsx"))
            if WORD_AVAILABLE:
                filetypes.insert(1, ("Archivos Word", "*.docx"))
            
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo",
                filetypes=filetypes
            )
            
            if not file_path:
                return
            
            # Validar que el archivo existe
            if not os.path.exists(file_path):
                messagebox.showerror("Error", "El archivo no existe")
                return
            
            # Extraer texto según el tipo de archivo
            content = ""
            file_ext = os.path.splitext(file_path)[1].lower()
            
            try:
                if file_ext == '.txt':
                    # Archivo de texto
                    try:
                        with open(file_path, 'r', encoding='utf-8') as file:
                            content = file.read()
                    except UnicodeDecodeError:
                        with open(file_path, 'r', encoding='latin-1') as file:
                            content = file.read()
                
                elif file_ext == '.docx':
                    # Archivo Word
                    if not WORD_AVAILABLE:
                        msg = "La biblioteca 'python-docx' no está instalada.\n"
                        msg += "Instale con: pip install python-docx"
                        messagebox.showerror("Error", msg)
                        return
                    doc = docx.Document(file_path)
                    paragraphs = []
                    for paragraph in doc.paragraphs:
                        paragraphs.append(paragraph.text)
                    
                    content = "\n".join(paragraphs)
                
                elif file_ext == '.xlsx':
                    # Archivo Excel
                    if not EXCEL_AVAILABLE:
                        messagebox.showerror("Error", "La biblioteca 'openpyxl' no está instalada.\n"
                                                     "Instale con: pip install openpyxl")
                        return
                    workbook = openpyxl.load_workbook(file_path, data_only=True)
                    sheets_content = []
                    for sheet in workbook.worksheets:
                        sheets_content.append(f"=== Hoja: {sheet.title} ===")
                        for row in sheet.iter_rows(values_only=True):
                            row_text = "\t".join([str(cell) if cell is not None else "" for cell in row])
                            sheets_content.append(row_text)
                    content = "\n".join(sheets_content)
                
                else:
                    messagebox.showerror("Formato no soportado", 
                                       f"El formato {file_ext} no es soportado.\n"
                                       "Use archivos .txt, .docx o .xlsx")
                    return
                    
            except Exception as e:
                messagebox.showerror("Error en lectura", f"No se puede leer el archivo.\n{str(e)}")
                return
            
            # Validar que el archivo no está vacío
            if not content or content.strip() == "":
                messagebox.showerror("Archivo vacío", 
                                   "El archivo está vacío o no contiene texto.\n"
                                   "Por favor, seleccione un archivo con contenido.")
                return
            
            self.current_file_path = file_path
            self.original_text = content
            
            # Guardar el tipo de archivo original
            self.original_file_type = file_ext[1:]  # Remover el punto (.txt -> txt)
            
            # Guardar el tamaño real del archivo original en disco
            self.original_file_size = os.path.getsize(file_path)
            
            # Mostrar el texto en la interfaz
            self.original_text_widget.delete(1.0, tk.END)
            preview_text = content[:5000]  # Mostrar primeros 5000 caracteres
            if len(content) > 5000:
                preview_text += "\n\n... (contenido truncado para visualización)"
            self.original_text_widget.insert(1.0, preview_text)
            
            # Actualizar estadísticas con el tamaño del archivo real
            self.original_size_label.config(text=f"{self.original_file_size} bytes")
            
            file_type = {'.txt': 'Texto', '.docx': 'Word', '.xlsx': 'Excel'}.get(file_ext, 'Archivo')
            messagebox.showinfo("Éxito", 
                              f"Archivo {file_type} cargado correctamente:\n"
                              f"{os.path.basename(file_path)}\n\n"
                              f"Tamaño del archivo: {self.original_file_size} bytes\n"
                              f"Caracteres extraídos: {len(content)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al cargar el archivo:\n{str(e)}")
    
    def compress_file(self):
        """Comprime el texto cargado usando LZ78"""
        try:
            if not self.original_text:
                messagebox.showwarning("Advertencia", "Primero debe cargar un archivo de texto")
                return
            
            # Realizar compresión
            dictionary, encoded_data = self.compressor.compress(self.original_text)
            self.compressed_data = {
                'dictionary': dictionary,
                'encoded_data': encoded_data,
                'original_size': self.original_file_size,  # Usar tamaño del archivo
                'file_type': self.original_file_type
            }
            
            # Mostrar diccionario
            dict_display = self.compressor.get_dictionary_display()
            self.dictionary_widget.delete(1.0, tk.END)
            total_entries = len(dictionary) - 1
            self.dictionary_widget.insert(1.0, f"Total de entradas: {total_entries}\n\n{dict_display}")
            
            # Calcular estadísticas comparando con archivo original
            compressed_size = self.calculate_compressed_size(encoded_data)
            original_size = self.original_file_size
            ratio = (original_size - compressed_size) / original_size * 100
            compression_ratio = ratio if original_size > 0 else 0

            self.compressed_size_label.config(text=f"{compressed_size} bytes")
            self.compression_ratio_label.config(text=f"{compression_ratio:.2f}%")

            # Mostrar ratio de compresión
            if compression_ratio > 0:
                ratio_msg = f"Compresión: {compression_ratio:.2f}%"
            else:
                ratio_msg = "El archivo aumentó de tamaño (no comprimible)"

            num_entries = len(dictionary) - 1
            num_pairs = len(encoded_data)
            messagebox.showinfo("Éxito", f"Archivo comprimido correctamente\n\n"
                                        f"Entradas en el diccionario: {num_entries}\n"
                                        f"Datos codificados: {num_pairs} pares\n"
                                        f"{ratio_msg}")

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al comprimir el archivo:\n{str(e)}")
    
    def calculate_compressed_size(self, encoded_data):
        """Calcula el tamaño real del archivo comprimido en bytes"""
        # Formato binario: cada entrada usa tamaño variable
        # 2 bytes para índice (permite hasta 65535 entradas)
        # 1 byte para el carácter
        size = 0
        size += len(encoded_data) * 3  # 2 bytes índice + 1 byte char
        size += 4  # Tamaño para almacenar longitud de datos
        return size

    def save_compressed_file(self):
        """Guarda el archivo comprimido en formato .lz78"""
        try:
            if not self.compressed_data:
                messagebox.showwarning("Advertencia", "Primero debe comprimir un archivo")
                return

            # Diálogo para guardar
            file_path = filedialog.asksaveasfilename(
                title="Guardar archivo comprimido",
                defaultextension=".lz78",
                filetypes=[("Archivos LZ78", "*.lz78"), ("Todos los archivos", "*.*")]
            )

            if not file_path:
                return

            # Guardar en formato binario eficiente
            try:
                self.save_to_binary(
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

                self.compressed_size_label.config(text=f"{actual_size} bytes")
                self.compression_ratio_label.config(text=f"{ratio:.2f}%")

                fname = os.path.basename(file_path)
                messagebox.showinfo("Éxito",
                    f"Archivo comprimido guardado correctamente:\n{fname}\n\n"
                    f"Tamaño original: {original_size} bytes\n"
                    f"Tamaño comprimido: {actual_size} bytes\n"
                    f"Ratio: {ratio:.2f}%")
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

            # Validar extensión
            if not file_path.endswith('.lz78'):
                msg = "El archivo debe tener extensión .lz78"
                messagebox.showwarning("Formato incorrecto", msg)
                return

            # Validar que el archivo existe
            if not os.path.exists(file_path):
                messagebox.showerror("Error", "El archivo no existe")
                return

            # Leer archivo comprimido en formato binario
            try:
                result = self.load_from_binary(file_path)
                dictionary, encoded_data, original_size, file_type = result

                self.compressed_data = {
                    'dictionary': dictionary,
                    'encoded_data': encoded_data,
                    'original_size': original_size,
                    'file_type': file_type
                }
                
                # Guardar el tipo de archivo para la descompresión
                self.original_file_type = file_type
            except ValueError as e:
                messagebox.showerror("Archivo incompatible", str(e))
                return
            except Exception as e:
                msg = f"Error al leer el archivo:\n{str(e)}"
                messagebox.showerror("Error en lectura/escritura", msg)
                return

            # Validar que no esté vacío
            if not self.compressed_data['encoded_data']:
                messagebox.showerror("Archivo vacío", "El archivo comprimido no contiene datos")
                return

            # Mostrar diccionario
            dictionary = self.compressed_data['dictionary']
            sorted_dict = sorted(dictionary.items(), key=lambda x: x[1])
            dict_list = [f"{idx}: '{string}'" for string, idx in sorted_dict if string != ""]
            dict_display = "\n".join(dict_list)

            self.loaded_dict_widget.delete(1.0, tk.END)
            total_entries = len(dictionary) - 1
            self.loaded_dict_widget.insert(1.0, f"Total de entradas: {total_entries}\n\n{dict_display}")

            # Actualizar estadísticas con tamaño real del archivo
            actual_size = os.path.getsize(file_path)
            original_size = self.compressed_data['original_size']

            self.original_size_label.config(text=f"{original_size} bytes")
            self.compressed_size_label.config(text=f"{actual_size} bytes")

            ratio = (original_size - actual_size) / original_size * 100
            compression_ratio = ratio if original_size > 0 else 0
            self.compression_ratio_label.config(text=f"{compression_ratio:.2f}%")

            fname = os.path.basename(file_path)
            type_names = {'txt': 'Texto', 'docx': 'Word', 'xlsx': 'Excel'}
            type_name = type_names.get(file_type, 'Desconocido')
            
            messagebox.showinfo("Éxito",
                f"Archivo comprimido cargado correctamente:\n{fname}\n\n"
                f"Tipo de archivo original: {type_name} (.{file_type})\n"
                f"Tamaño original: {original_size} bytes\n"
                f"Tamaño comprimido: {actual_size} bytes\n"
                f"Ratio: {compression_ratio:.2f}%")

        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al cargar el archivo:\n{str(e)}")
    
    def decompress_file(self):
        """Descomprime el archivo cargado"""
        try:
            if not self.compressed_data:
                messagebox.showwarning("Advertencia", "Primero debe cargar un archivo comprimido")
                return
            
            # Convertir encoded_data de lista de listas a lista de tuplas
            encoded_data = [tuple(item) for item in self.compressed_data['encoded_data']]
            dictionary = self.compressed_data['dictionary']
            
            # Descomprimir
            decompressed_text = self.compressor.decompress(dictionary, encoded_data)
            
            # Mostrar texto descomprimido
            self.decompressed_text_widget.delete(1.0, tk.END)
            self.decompressed_text_widget.insert(1.0, decompressed_text)
            
            self.original_text = decompressed_text
            
            messagebox.showinfo("Éxito", "Archivo descomprimido correctamente")
            
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al descomprimir el archivo:\n{str(e)}")
    
    def save_decompressed_file(self):
        """Guarda el archivo descomprimido en su formato original"""
        try:
            text = self.decompressed_text_widget.get(1.0, tk.END).strip()

            if not text:
                messagebox.showwarning("Advertencia", "No hay texto descomprimido para guardar")
                return

            # Determinar el tipo de archivo y extensión
            file_type = self.original_file_type
            type_names = {
                'txt': 'Texto',
                'docx': 'Word',
                'xlsx': 'Excel'
            }
            
            extensions = {
                'txt': '.txt',
                'docx': '.docx',
                'xlsx': '.xlsx'
            }

            # Para Word y Excel, preguntar si desea guardar como texto
            save_as_text = False
            if file_type in ['docx', 'xlsx']:
                result = messagebox.askyesnocancel(
                    "Formato de guardado",
                    f"El archivo original era {type_names[file_type]}.\n\n"
                    "¿Desea guardar como archivo de texto (.txt)?\n\n"
                    "• SÍ: Guardar como .txt (tamaño más pequeño, sin formato)\n"
                    "• NO: Guardar como .{} (puede ser más grande)\n"
                    "• Cancelar: No guardar".format(file_type)
                )
                
                if result is None:  # Cancelar
                    return
                save_as_text = result

            # Configurar el diálogo según la elección
            if save_as_text or file_type == 'txt':
                default_ext = '.txt'
                type_name = 'Texto'
                filetypes = [("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
            else:
                default_ext = extensions.get(file_type, '.txt')
                type_name = type_names.get(file_type, 'Texto')
                if file_type == 'docx':
                    filetypes = [("Archivos Word", "*.docx"), ("Todos los archivos", "*.*")]
                elif file_type == 'xlsx':
                    filetypes = [("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
                else:
                    filetypes = [("Todos los archivos", "*.*")]

            # Diálogo para guardar
            file_path = filedialog.asksaveasfilename(
                title=f"Guardar archivo {type_name} descomprimido",
                defaultextension=default_ext,
                filetypes=filetypes
            )

            if not file_path:
                return

            # Guardar según el formato
            try:
                if save_as_text or file_type == 'txt':
                    # Guardar como texto plano
                    with open(file_path, 'w', encoding='utf-8') as file:
                        file.write(text)

                elif file_type == 'docx':
                    # Guardar como documento Word - minimalista
                    if not WORD_AVAILABLE:
                        msg = "No se puede guardar en formato Word.\n"
                        msg += "La biblioteca 'python-docx' no está instalada."
                        messagebox.showerror("Error", msg)
                        return

                    doc = docx.Document()
                    paragraph = doc.add_paragraph(text)
                    paragraph.style = 'Normal'
                    doc.save(file_path)

                elif file_type == 'xlsx':
                    # Guardar como Excel
                    if not EXCEL_AVAILABLE:
                        messagebox.showerror("Error",
                            "No se puede guardar en formato Excel.\n"
                            "La biblioteca 'openpyxl' no está instalada.")
                        return

                    workbook = openpyxl.Workbook()
                    workbook.remove(workbook.active)  # Remover hoja por defecto

                    # Procesar el texto para reconstruir las hojas
                    lines = text.split('\n')
                    current_sheet = None
                    row_num = 1

                    for line in lines:
                        if line.startswith('=== Hoja: ') and line.endswith(' ==='):
                            # Nueva hoja
                            sheet_name = line.replace('=== Hoja: ', '').replace(' ===', '')
                            current_sheet = workbook.create_sheet(title=sheet_name)
                            row_num = 1
                        elif current_sheet is not None and line.strip():
                            # Dividir por tabuladores y agregar fila
                            cells = line.split('\t')
                            for col_num, cell_value in enumerate(cells, start=1):
                                if cell_value.strip():
                                    current_sheet.cell(row=row_num, column=col_num, value=cell_value)
                            row_num += 1

                    # Si no se creó ninguna hoja, crear una por defecto
                    if len(workbook.worksheets) == 0:
                        sheet = workbook.create_sheet(title="Hoja1")
                        lines = text.split('\n')
                        for row_num, line in enumerate(lines, start=1):
                            cells = line.split('\t')
                            for col_num, cell_value in enumerate(cells, start=1):
                                if cell_value.strip():
                                    sheet.cell(row=row_num, column=col_num, value=cell_value)

                    workbook.save(file_path)

                else:
                    # Formato desconocido, guardar como texto
                    with open(file_path, 'w', encoding='utf-8') as file:
                        file.write(text)

                fname = os.path.basename(file_path)
                messagebox.showinfo("Éxito",
                    f"Archivo {type_name} descomprimido guardado correctamente:\n{fname}")

            except Exception as e:
                msg = f"No se pudo guardar el archivo:\n{str(e)}"
                messagebox.showerror("Error en lectura/escritura", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el archivo descomprimido:\n{str(e)}")


def main():
    """Función principal para ejecutar la aplicación"""
    root = tk.Tk()
    app = LZ78Application(root)
    root.mainloop()


if __name__ == "__main__":
    main()
