import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math
import ast
import operator

# Dependencias opcionales para voz:
# pip install SpeechRecognition pyttsx3 requests
# En Windows puede requerir PyAudio (instalación por wheel). Si no quieres voz, funciona sin esas libs.
try:
    import speech_recognition as sr
    import pyttsx3
    VOICE_AVAILABLE = True
except Exception:
    VOICE_AVAILABLE = False

### CONFIGURACIÓN DEL TAMAÑO DE LA CALCULADORA (Tamaño de ventana) ---
root = tk.Tk()
root.title("CALCULADORA GRUPO III")
root.geometry("900x600")
root.resizable(True, True)

### CREACIÓN DE SECCIÓNES DE LA CALCULADORA (tres secciones verticales)

### Sección Izquierda (Principal-Calculadora-Teclado numérico)
sec_izq = tk.Frame(root, bg="#A7C7E7", padx=10, pady=10)
sec_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

### Sección Central (Ventana Secundaria - Historial de cálculo)
sec_central = tk.Frame(root, bg="#FFFFFF", padx=10, pady=10)
sec_central.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

### Sección Derecha (Módulos específicos - Botones)
sec_der = tk.Frame(root, bg="#A8E6CF", padx=10, pady=10)
sec_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# --- Utilidades: evaluación segura de expresiones ---
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod,
}

def safe_eval(expr):
    """Evalúa expresiones aritméticas de forma segura usando ast."""
    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Num):  # <number>
            return node.n
        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type in ALLOWED_OPERATORS:
                return ALLOWED_OPERATORS[op_type](_eval(node.left), _eval(node.right))
            raise ValueError("Operador no permitido")
        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type in ALLOWED_OPERATORS:
                return ALLOWED_OPERATORS[op_type](_eval(node.operand))
            raise ValueError("Operador unario no permitido")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            # permitir funciones matemáticas: sin, cos, tan, sqrt, log, pow
            fname = node.func.id
            args = [_eval(a) for a in node.args]
            if fname == 'sqrt':
                return math.sqrt(args[0])
            if fname == 'sin':
                return math.sin(args[0])
            if fname == 'cos':
                return math.cos(args[0])
            if fname == 'tan':
                return math.tan(args[0])
            if fname == 'log':
                return math.log(args[0])
            if fname == 'pow':
                return math.pow(args[0], args[1])
            raise ValueError("Función no permitida")
        raise ValueError("Expresión no permitida")
    node = ast.parse(expr, mode='eval')
    return _eval(node)

# --- Voz: funciones simples (si están disponibles) ---
if VOICE_AVAILABLE:
    recognizer = sr.Recognizer()
    tts = pyttsx3.init()
    def speak(text):
        tts.say(text)
        tts.runAndWait()
    def listen(timeout=5, phrase_time_limit=6):
        with sr.Microphone() as mic:
            recognizer.adjust_for_ambient_noise(mic, duration=0.5)
            audio = recognizer.listen(mic, timeout=timeout, phrase_time_limit=phrase_time_limit)
        try:
            return recognizer.recognize_google(audio, language="es-ES")
        except Exception:
            return None
else:
    def speak(text):
        print("TTS:", text)
    def listen(*args, **kwargs):
        return None

# --- Historial (centro) ---
history = []
def crear_modulo_historial(parent):
    lbl = tk.Label(parent, text="Historial de Cálculos", font=('Arial', 14, 'bold'), bg="#FFFFFF")
    lbl.pack(pady=5)
    listbox = tk.Listbox(parent)
    listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def actualizar():
        listbox.delete(0, tk.END)
        for item in history[-100:]:
            listbox.insert(tk.END, item)

    def exportar():
        if not history:
            messagebox.showinfo("Exportar", "Historial vacío")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto","*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(history))
            messagebox.showinfo("Exportar", "Historial exportado")

    def limpiar_historial():
        if messagebox.askyesno("Limpiar", "¿Eliminar todo el historial?"):
            history.clear()
            actualizar()

    def leer_historial():
        if not history:
            speak("No hay entradas en el historial")
        else:
            speak("Últimas operaciones: " + ". ".join(history[-5:]))

    btn_frame = tk.Frame(parent, bg="#FFFFFF")
    btn_frame.pack(fill=tk.X, pady=5)
    tk.Button(btn_frame, text="Exportar", command=exportar).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Limpiar", command=limpiar_historial).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Leer (Voz)", command=leer_historial).pack(side=tk.LEFT, padx=5)

    return actualizar

# --- Calculadora multifunción (izquierda) con reconocimiento de voz ---
def crear_calculadora_multifuncion(parent, registrar_historial):
    titulo = tk.Label(parent, text="Calculadora Multifunción", font=('Arial', 16, 'bold'), bg="#A7C7E7")
    titulo.pack(pady=5)

    display = tk.Entry(parent, font=('Arial', 24), justify='right', bd=8)
    display.pack(fill=tk.X, padx=5, pady=5)

    boton_frame = tk.Frame(parent, bg="#A7C7E7")
    boton_frame.pack()

    # Funciones básicas
    def agregar(texto):
        display.insert(tk.END, texto)

    def limpiar():
        display.delete(0, tk.END)

    def calcular():
        expr = display.get()
        try:
            resultado = safe_eval(expr)
            display.delete(0, tk.END)
            display.insert(0, str(resultado))
            entry = f"{expr} = {resultado}"
            history.append(entry)
            registrar_historial()
        except Exception:
            display.delete(0, tk.END)
            display.insert(0, "Error")

    # Botones
    filas = [
        ['7','8','9','/','sqrt('],
        ['4','5','6','*','('],
        ['1','2','3','-',')'],
        ['0','.','%','+','^'],
        ['C','ANS','=', 'sin(','cos(']
    ]
    def btn_cmd(val):
        if val == 'C':
            limpiar()
        elif val == '=':
            calcular()
        elif val == 'ANS':
            # intenta usar el último resultado
            if history:
                last = history[-1].split('=')[-1].strip()
                agregar(last)
        elif val == '^':
            agregar("**")
        else:
            agregar(val)

    for r, fila in enumerate(filas):
        for c, val in enumerate(fila):
            b = tk.Button(boton_frame, text=val, width=6, height=2,
                          command=lambda v=val: btn_cmd(v))
            b.grid(row=r, column=c, padx=2, pady=2)

    # Operadores adicionales (por teclado)
    def on_enter(event):
        calcular()
    display.bind("<Return>", on_enter)

    # Voz: botón para dictar la expresión
    def voice_input_calc():
        if not VOICE_AVAILABLE:
            messagebox.showinfo("Voz", "Reconocimiento de voz no está disponible. Instala SpeechRecognition y PyAudio.")
            return
        speak("Habla tu operación")
        text = listen()
        if not text:
            messagebox.showinfo("Voz", "No se entendió. Intenta de nuevo.")
            return
        # reemplazos básicos en español
        txt = text.lower()
        txt = txt.replace("por", "*").replace("x", "*")
        txt = txt.replace("entre", "/").replace("dividido", "/")
        txt = txt.replace("más", "+").replace("mas", "+").replace("menos", "-")
        txt = txt.replace("potencia", "**").replace("elevado a", "**")
        txt = txt.replace("punto", ".")
        # eliminar palabras extras
        for w in ["calcula", "calcular", "resultado", "igual", "a"]:
            txt = txt.replace(w, " ")
        # intentar evaluar
        try:
            resultado = safe_eval(txt)
            display.delete(0, tk.END)
            display.insert(0, str(resultado))
            entry = f"{text} -> {resultado}"
            history.append(entry)
            registrar_historial()
            speak(f"El resultado es {resultado}")
        except Exception:
            messagebox.showinfo("Voz", f"No se pudo evaluar: {text}")

    tk.Button(parent, text="Dictar (voz)", command=voice_input_calc).pack(pady=6)

# --- Pestañas en sección derecha con 5 módulos más (sumando con la calculadora hacen 6 módulos totales) ---
notebook = ttk.Notebook(sec_der)
notebook.pack(fill=tk.BOTH, expand=True)

# Tab 1: Conversión de Unidades
tab_conv = tk.Frame(notebook, bg="#A8E6CF")
notebook.add(tab_conv, text="Conversión")

def crear_modulo_conversion_en_tab(parent):
    titulo = tk.Label(parent, text="Conversión de Unidades", font=('Arial', 14, 'bold'), bg="#A8E6CF")
    titulo.pack(pady=8)
    frame = tk.Frame(parent, bg="#A8E6CF")
    frame.pack(pady=5)
    valor_entrada = tk.Entry(frame, font=('Arial', 12), width=12)
    valor_entrada.pack(side=tk.LEFT, padx=5)
    unidad_origen = tk.StringVar()
    unidad_destino = tk.StringVar()
    conversiones = {
        'Metros': 1,
        'Kilómetros': 0.001,
        'Centímetros': 100,
        'Milímetros': 1000,
        'Pulgadas': 39.3701
    }
    unidades = list(conversiones.keys())
    desde = ttk.Combobox(parent, textvariable=unidad_origen, values=unidades, width=14)
    desde.pack(pady=4)
    desde.set("Metros")
    hacia = ttk.Combobox(parent, textvariable=unidad_destino, values=unidades, width=14)
    hacia.pack(pady=4)
    hacia.set("Centímetros")
    resultado_label = tk.Label(parent, text="Resultado", bg="#A8E6CF", wraplength=220)
    resultado_label.pack(pady=6)
    def convertir():
        try:
            v = float(valor_entrada.get())
            desde_v = conversiones[unidad_origen.get()]
            hasta_v = conversiones[unidad_destino.get()]
            metros = v / desde_v
            result = metros * hasta_v
            resultado_label.config(text=f"{v} {unidad_origen.get()} = {result:.4f} {unidad_destino.get()}")
            history.append(f"Conv: {v} {unidad_origen.get()} -> {result:.4f} {unidad_destino.get()}")
            actualizar_historial()
        except Exception:
            resultado_label.config(text="Error")
    tk.Button(parent, text="Convertir", command=convertir, bg="#4CAF50", fg="white").pack(pady=6)

    def voz_convertir():
        if not VOICE_AVAILABLE:
            messagebox.showinfo("Voz", "Reconocimiento de voz no disponible")
            return
        speak("Di por ejemplo: convertir cinco metros a centímetros")
        text = listen()
        if not text:
            messagebox.showinfo("Voz", "No se entendió")
            return
        txt = text.lower()
        txt = txt.replace("a", " a ")
        # intentar extraer números y unidades simples
        palabras = txt.split()
        numeros_map = {
            "cero":"0","uno":"1","dos":"2","tres":"3","cuatro":"4","cinco":"5",
            "seis":"6","siete":"7","ocho":"8","nueve":"9","diez":"10","veinte":"20"
        }
        # reemplazar palabras numerales (muy básico)
        for k,v in numeros_map.items():
            txt = txt.replace(k, v)
        # buscar patrón número unidad a unidad
        parts = txt.split()
        try:
            # encontrar primer número
            num = None
            src = None
            dst = None
            for i,p in enumerate(parts):
                try:
                    float(p)
                    num = p
                    if i+1 < len(parts):
                        src = parts[i+1].capitalize()
                    # buscar 'a' y el siguiente
                    if 'a' in parts:
                        idx = parts.index('a')
                        if idx+1 < len(parts):
                            dst = parts[idx+1].capitalize()
                    break
                except:
                    pass
            if num and src and dst and src in conversiones and dst in conversiones:
                valor_entrada.delete(0, tk.END)
                valor_entrada.insert(0, num)
                unidad_origen.set(src)
                unidad_destino.set(dst)
                convertir()
                speak("Conversión realizada")
            else:
                messagebox.showinfo("Voz", f"No se pudo interpretar: {text}")
        except Exception:
            messagebox.showinfo("Voz", "Error al interpretar")

    tk.Button(parent, text="Dictar conversión", command=voz_convertir).pack(pady=4)

# Tab 2: Calculadora Científica
tab_cient = tk.Frame(notebook, bg="#A8E6CF")
notebook.add(tab_cient, text="Científica")

def crear_modulo_cientifica(parent):
    titulo = tk.Label(parent, text="Funciones Científicas", font=('Arial', 14, 'bold'), bg="#A8E6CF")
    titulo.pack(pady=6)
    entry = tk.Entry(parent, font=('Arial', 14))
    entry.pack(pady=4)
    res_lbl = tk.Label(parent, text="Resultado", bg="#A8E6CF")
    res_lbl.pack(pady=4)
    def aplicar(func):
        try:
            v = float(entry.get())
            if func == 'sqrt':
                r = math.sqrt(v)
            elif func == 'sin':
                r = math.sin(math.radians(v))
            elif func == 'cos':
                r = math.cos(math.radians(v))
            elif func == 'tan':
                r = math.tan(math.radians(v))
            elif func == 'log':
                r = math.log(v)
            res_lbl.config(text=str(r))
            history.append(f"{func}({v}) = {r}")
            actualizar_historial()
        except Exception:
            res_lbl.config(text="Error")
    btns = ['sqrt','sin','cos','tan','log']
    for b in btns:
        tk.Button(parent, text=b, command=lambda f=b: aplicar(f)).pack(side=tk.LEFT, padx=6, pady=6)

# Tab 3: Conversor de Moneda (tasas estáticas)
tab_mon = tk.Frame(notebook, bg="#A8E6CF")
notebook.add(tab_mon, text="Moneda")

def crear_modulo_moneda(parent):
    tk.Label(parent, text="Convertidor de Moneda (tasas fijas)", bg="#A8E6CF").pack(pady=6)
    entry = tk.Entry(parent)
    entry.pack()
    from_var = tk.StringVar()
    to_var = tk.StringVar()
    rates = {'USD':1.0, 'EUR':0.92, 'MXN':17.5, 'COP':4000}
    ttk.Combobox(parent, textvariable=from_var, values=list(rates.keys())).pack(pady=4)
    ttk.Combobox(parent, textvariable=to_var, values=list(rates.keys())).pack(pady=4)
    from_var.set('USD'); to_var.set('EUR')
    res = tk.Label(parent, text="", bg="#A8E6CF")
    res.pack(pady=6)
    def convertir():
        try:
            v = float(entry.get())
            r = v / rates[from_var.get()] * rates[to_var.get()]
            res.config(text=f"{r:.2f} {to_var.get()}")
            history.append(f"Moneda: {v} {from_var.get()} -> {r:.2f} {to_var.get()}")
            actualizar_historial()
        except Exception:
            res.config(text="Error")
    tk.Button(parent, text="Convertir", command=convertir).pack(pady=4)

# Tab 4: Notas / Recordatorios (con voz para dictar)
tab_notas = tk.Frame(notebook, bg="#A8E6CF")
notebook.add(tab_notas, text="Notas")

def crear_modulo_notas(parent):
    tk.Label(parent, text="Notas rápidas", bg="#A8E6CF").pack(pady=6)
    text = tk.Text(parent, height=8)
    text.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
    def guardar():
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text.get("1.0", tk.END))
    def dictar():
        if not VOICE_AVAILABLE:
            messagebox.showinfo("Voz", "Reconocimiento de voz no disponible")
            return
        speak("Empieza a dictar tu nota")
        t = listen()
        if t:
            text.insert(tk.END, t + "\n")
            speak("Nota agregada")
        else:
            messagebox.showinfo("Voz", "No se entendió")
    btnf = tk.Frame(parent, bg="#A8E6CF")
    btnf.pack(pady=4)
    tk.Button(btnf, text="Guardar", command=guardar).pack(side=tk.LEFT, padx=4)
    tk.Button(btnf, text="Dictar nota", command=dictar).pack(side=tk.LEFT, padx=4)

# Tab 5: Config / Ayuda (voz ON/OFF info)
tab_help = tk.Frame(notebook, bg="#A8E6CF")
notebook.add(tab_help, text="Ayuda/Voz")

def crear_modulo_ayuda(parent):
    tk.Label(parent, text="Ayuda y configuración de voz", bg="#A8E6CF", font=('Arial',12,'bold')).pack(pady=8)
    txt = "Dependencias voz:\nSpeechRecognition, PyAudio (micro), pyttsx3 (TTS).\nSi voz no funciona, instala las librerías."
    tk.Label(parent, text=txt, bg="#A8E6CF", justify=tk.LEFT).pack(padx=8)
    status = "Disponible" if VOICE_AVAILABLE else "No disponible"
    tk.Label(parent, text=f"Reconocimiento de voz: {status}", bg="#A8E6CF").pack(pady=6)
    def probar_voz():
        if not VOICE_AVAILABLE:
            messagebox.showinfo("Voz", "No disponible")
            return
        speak("Prueba de voz. Di algo después del bip.")
        text = listen()
        messagebox.showinfo("Voz", f"Escuchado: {text}")
    tk.Button(parent, text="Probar voz", command=probar_voz).pack(pady=4)

# --- Crear módulos y conectar historial ---
actualizar_historial = crear_modulo_historial(sec_central)
crear_calculadora_multifuncion(sec_izq, actualizar_historial)
crear_modulo_conversion_en_tab(tab_conv)
crear_modulo_cientifica(tab_cient)
crear_modulo_moneda(tab_mon)
crear_modulo_notas(tab_notas)
crear_modulo_ayuda(tab_help)

# --- Iniciar ---
root.mainloop()
