"""
Vista principal - Interfaz gráfica de la aplicación
"""

import tkinter as tk
from tkinter import ttk, scrolledtext


class MainView:
    """Vista principal de la aplicación LZ78"""

    def __init__(self, root):
        self.root = root
        self.root.title("Compresor LZ78 - Archivos de Texto, Word y Excel")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # Referencias a widgets que necesitará el controlador
        self.original_text_widget = None
        self.dictionary_widget = None
        self.loaded_dict_widget = None
        self.decompressed_text_widget = None
        self.original_size_label = None
        self.compressed_size_label = None
        self.compression_ratio_label = None

        self.setup_ui()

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
        self.stats_frame = ttk.LabelFrame(
            self.root, text="Estadísticas de Rendimiento", padding=10
        )
        self.stats_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.setup_stats_frame()

    def setup_compression_tab(self):
        """Configura la pestaña de compresión"""
        # Frame de botones superiores
        btn_frame = ttk.Frame(self.compression_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        self.btn_load_file = ttk.Button(
            btn_frame, text="📁 Cargar Archivo (TXT/DOCX/XLSX)"
        )
        self.btn_load_file.pack(side=tk.LEFT, padx=5)

        self.btn_compress = ttk.Button(btn_frame, text="🗜️ Comprimir")
        self.btn_compress.pack(side=tk.LEFT, padx=5)

        self.btn_save_compressed = ttk.Button(btn_frame, text="💾 Guardar Comprimido")
        self.btn_save_compressed.pack(side=tk.LEFT, padx=5)

        # Frame para el texto original
        text_frame = ttk.LabelFrame(
            self.compression_frame, text="Texto Original", padding=10
        )
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.original_text_widget = scrolledtext.ScrolledText(
            text_frame, height=10, wrap=tk.WORD
        )
        self.original_text_widget.pack(fill=tk.BOTH, expand=True)

        # Frame para el diccionario
        dict_frame = ttk.LabelFrame(
            self.compression_frame, text="Diccionario Generado (LZ78)", padding=10
        )
        dict_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.dictionary_widget = scrolledtext.ScrolledText(
            dict_frame, height=8, wrap=tk.WORD
        )
        self.dictionary_widget.pack(fill=tk.BOTH, expand=True)

    def setup_decompression_tab(self):
        """Configura la pestaña de descompresión"""
        # Frame de botones superiores
        btn_frame = ttk.Frame(self.decompression_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        self.btn_load_compressed = ttk.Button(
            btn_frame, text="📁 Cargar Archivo Comprimido (.lz78)"
        )
        self.btn_load_compressed.pack(side=tk.LEFT, padx=5)

        self.btn_decompress = ttk.Button(btn_frame, text="📂 Descomprimir")
        self.btn_decompress.pack(side=tk.LEFT, padx=5)

        self.btn_save_decompressed = ttk.Button(
            btn_frame, text="💾 Guardar Descomprimido"
        )
        self.btn_save_decompressed.pack(side=tk.LEFT, padx=5)

        # Frame para el diccionario cargado
        dict_frame = ttk.LabelFrame(
            self.decompression_frame, text="Estructura Interna - Diccionario", padding=10
        )
        dict_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.loaded_dict_widget = scrolledtext.ScrolledText(
            dict_frame, height=8, wrap=tk.WORD
        )
        self.loaded_dict_widget.pack(fill=tk.BOTH, expand=True)

        # Frame para el texto descomprimido
        text_frame = ttk.LabelFrame(
            self.decompression_frame, text="Texto Descomprimido", padding=10
        )
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.decompressed_text_widget = scrolledtext.ScrolledText(
            text_frame, height=10, wrap=tk.WORD
        )
        self.decompressed_text_widget.pack(fill=tk.BOTH, expand=True)

    def setup_stats_frame(self):
        """Configura el frame de estadísticas"""
        stats_grid = ttk.Frame(self.stats_frame)
        stats_grid.pack(fill=tk.X)

        # Etiquetas de estadísticas
        ttk.Label(stats_grid, text="Tamaño Original:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        self.original_size_label = ttk.Label(stats_grid, text="0 bytes", foreground="blue")
        self.original_size_label.grid(row=0, column=1, sticky=tk.W, padx=5)

        ttk.Label(stats_grid, text="Tamaño Comprimido:").grid(
            row=0, column=2, sticky=tk.W, padx=5
        )
        self.compressed_size_label = ttk.Label(
            stats_grid, text="0 bytes", foreground="blue"
        )
        self.compressed_size_label.grid(row=0, column=3, sticky=tk.W, padx=5)

        ttk.Label(stats_grid, text="Porcentaje de Compresión:").grid(
            row=0, column=4, sticky=tk.W, padx=5
        )
        self.compression_ratio_label = ttk.Label(
            stats_grid, text="0%", foreground="green", font=("Arial", 10, "bold")
        )
        self.compression_ratio_label.grid(row=0, column=5, sticky=tk.W, padx=5)

    def set_controller(self, controller):
        """Conecta la vista con el controlador"""
        self.btn_load_file.config(command=controller.load_file)
        self.btn_compress.config(command=controller.compress_file)
        self.btn_save_compressed.config(command=controller.save_compressed_file)
        self.btn_load_compressed.config(command=controller.load_compressed_file)
        self.btn_decompress.config(command=controller.decompress_file)
        self.btn_save_decompressed.config(command=controller.save_decompressed_file)
