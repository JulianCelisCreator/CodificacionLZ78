"""
Aplicación LZ78 con arquitectura MVC
Punto de entrada principal
"""

import tkinter as tk
from views.main_view import MainView
from controllers.main_controller import MainController


def main():
    """Función principal de la aplicación"""
    # Crear ventana principal
    root = tk.Tk()

    # Crear vista
    view = MainView(root)

    # Crear controlador (que también crea el modelo)
    controller = MainController(view)

    # Iniciar aplicación
    root.mainloop()


if __name__ == "__main__":
    main()
