import json
import os
import tkinter as tk
from tkinter import scrolledtext

# --- BASE DE DATOS INICIALES ---
ARCHIVO_BD = 'conocimiento.json'
CONOCIMIENTO_INICIAL = {
    "hola": "¡Hola! ¿Cómo estás?",
    "muy bien": "¿De qué te gustaría hablar hoy?",
    "adios": "¡Hasta luego! Que tengas un excelente día."
}

def cargar_conocimiento():
    if not os.path.exists(ARCHIVO_BD):
        guardar_conocimiento(CONOCIMIENTO_INICIAL)
        return CONOCIMIENTO_INICIAL
    with open(ARCHIVO_BD, 'r', encoding='utf-8') as archivo:
        return json.load(archivo)

def guardar_conocimiento(datos):
    with open(ARCHIVO_BD, 'w', encoding='utf-8') as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)

# --- INTERFAZ GRÁFICA ---
class ChatBotGUI:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Módulo de Adquisición de Conocimiento")
        self.ventana.geometry("450x550")
        
        # Variables de estado
        self.conocimiento = cargar_conocimiento()
        self.esperando_respuesta_nueva = False
        self.pregunta_desconocida = ""

        # 1. Área de historial del chat (ScrolledText)
        self.area_chat = scrolledtext.ScrolledText(ventana, wrap=tk.WORD, state='disabled', font=("Arial", 10))
        self.area_chat.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # 2. Caja de texto para escribir
        self.entrada_usuario = tk.Entry(ventana, font=("Arial", 12))
        self.entrada_usuario.pack(padx=10, pady=(0, 10), fill=tk.X)
        # Enviar también al presionar "Enter"
        self.entrada_usuario.bind("<Return>", self.procesar_entrada) 

        # 3. Botón de Enviar
        self.btn_enviar = tk.Button(ventana, text="Enviar", command=self.procesar_entrada, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_enviar.pack(pady=(0, 10))

        # Mensaje de bienvenida
        self.mostrar_mensaje("Bot: ¡Hola! Soy un bot en aprendizaje. Escribe 'salir' para terminar.", "bot")

    def mostrar_mensaje(self, mensaje, remitente):
        """Muestra el mensaje en la pantalla y hace scroll hacia abajo."""
        self.area_chat.config(state='normal') # Habilitar para escribir
        
        if remitente == "usuario":
            self.area_chat.insert(tk.END, f"Tú: {mensaje}\n")
        else:
            self.area_chat.insert(tk.END, f"{mensaje}\n\n")
            
        self.area_chat.config(state='disabled') # Deshabilitar para que el usuario no edite el historial
        self.area_chat.yview(tk.END) # Autoscroll al final

    def procesar_entrada(self, event=None):
        """Lógica para leer lo que escribió el usuario y decidir qué hacer."""
        texto = self.entrada_usuario.get().strip()
        if not texto:
            return # No hacer nada si se envía vacío

        self.mostrar_mensaje(texto, "usuario")
        self.entrada_usuario.delete(0, tk.END) # Limpiar la caja de texto
        
        texto_lower = texto.lower()

        # Si el bot estaba esperando que le enseñes algo
        if self.esperando_respuesta_nueva:
            self.conocimiento[self.pregunta_desconocida] = texto
            guardar_conocimiento(self.conocimiento)
            self.mostrar_mensaje("Bot: ¡Genial! He guardado esa respuesta en mi base de datos.", "bot")
            self.esperando_respuesta_nueva = False
            return

        # Si el usuario quiere salir
        if texto_lower == 'salir':
            self.mostrar_mensaje("Bot: ¡Adiós! Fue un placer.", "bot")
            self.entrada_usuario.config(state='disabled')
            self.btn_enviar.config(state='disabled')
            return

        # Flujo normal: buscar en la base de datos
        if texto_lower in self.conocimiento:
            self.mostrar_mensaje(f"Bot: {self.conocimiento[texto_lower]}", "bot")
        else:
            # Si no sabe la respuesta, cambia su estado para aprender en el siguiente turno
            self.pregunta_desconocida = texto_lower
            self.esperando_respuesta_nueva = True
            self.mostrar_mensaje("Bot: Aún no sé cómo responder a eso. ¿Qué debería decir?", "bot")

# --- EJECUCIÓN ---
if __name__ == "__main__":
    raiz = tk.Tk()
    app = ChatBotGUI(raiz)
    raiz.mainloop()