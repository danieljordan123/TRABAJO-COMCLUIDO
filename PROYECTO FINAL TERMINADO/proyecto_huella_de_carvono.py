import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sys
import subprocess
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from reportlab.lib.utils import ImageReader
import webbrowser

# Diccionario de usuarios (puedes cambiarlo)
usuarios = {"daniel": "71079206"}

# Función para centrar ventanas
def centrar_ventana(win, ancho=400, alto=300):
    win.update_idletasks()
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = (screen_width // 2) - (ancho // 2)
    y = (screen_height // 2) - (alto // 2)
    win.geometry(f"{ancho}x{alto}+{x}+{y}")

# --- SIMULADOR DE HUELLA DE CARBONO ---
def abrir_simulador():
    def calcular_transporte(km_auto, tipo_combustible):
        try:
            km_auto = float(km_auto)
        except ValueError:
            return 0, "Distancia inválida, por favor ingrese un número válido para la distancia"
        tipo_combustible = tipo_combustible.lower()
        if tipo_combustible == "gasolina":
            factor = 2.31
            consumo_litros = km_auto / 12
            co2 = consumo_litros * factor * 52
        elif tipo_combustible == "diésel":
            factor = 2.68
            consumo_litros = km_auto / 14
            co2 = consumo_litros * factor * 52
        elif tipo_combustible == "eléctrico":
            factor = 0.1
            co2 = km_auto * factor * 52
        else:
            return 0, "Tipo de combustible no reconocido. Selecciona entre gasolina, diésel o eléctrico."
        return co2, ""

    def calcular_energia(kwh_mes):
        try:
            kwh_mes = float(kwh_mes)
        except ValueError:
            return 0, "Consumo de energía inválido, por favor ingrese un número válido."
        co2 = kwh_mes * 12 * 0.4
        return co2, ""

    def calcular_alimentacion(dieta):
        dieta = dieta.lower()
        if dieta == "carnívora":
            co2 = 3.3 * 365
        elif dieta == "mixta":
            co2 = 2.5 * 365
        elif dieta == "vegetariana":
            co2 = 1.7 * 365
        elif dieta == "vegana":
            co2 = 1.5 * 365
        else:
            return 0, "Tipo de dieta no reconocido. Selecciona entre carnívora, mixta, vegetariana o vegana."
        return co2, ""

    def mostrar_resultado(resultado, co2_transporte, co2_energia, co2_alimentacion):
        ventana_res = tk.Toplevel()
        ventana_res.title("Resultado de la Huella de Carbono")
        ventana_res.configure(bg="#a0d8f1")
        centrar_ventana(ventana_res, 650, 850)  # Ajustado para espacio extra

    # Mostrar texto del resultado
        text = tk.Text(ventana_res, width=70, height=10, bg="#d4f0fb", fg="black")
        text.insert(tk.END, resultado)
        text.config(state=tk.DISABLED)
        text.pack(padx=10, pady=10)

        categorias = ['Transporte', 'Energía', 'Alimentación']
        valores = [co2_transporte, co2_energia, co2_alimentacion]

    # --- GRÁFICA DE BARRAS ---
        plt.figure(figsize=(4,3))
        plt.bar(categorias, valores)
        plt.tight_layout()
        grafica_barras = "grafica_barras_temp.png"
        plt.savefig(grafica_barras)
        plt.close()

        img_barras = Image.open(grafica_barras).resize((350, 250))
        barras_tk = ImageTk.PhotoImage(img_barras)
        label_barras = tk.Label(ventana_res, image=barras_tk, bg="#a0d8f1")
        label_barras.image = barras_tk
        label_barras.pack(pady=5)

    # --- GRÁFICA DE PASTEL ---
        plt.figure(figsize=(4,3))
        plt.pie(valores, labels=categorias, autopct='%1.1f%%', startangle=90)
        plt.tight_layout()
        grafica_pie = "grafica_pie_temp.png"
        plt.savefig(grafica_pie)
        plt.close()

        img_pie = Image.open(grafica_pie).resize((350, 250))
        pie_tk = ImageTk.PhotoImage(img_pie)
        label_pie = tk.Label(ventana_res, image=pie_tk, bg="#a0d8f1")
        label_pie.image = pie_tk
        label_pie.pack(pady=5)

    # --- BOTÓN GUARDAR PDF ---
        btn_pdf = ttk.Button(
            ventana_res, 
            text="Guardar PDF", 
            command=lambda: guardar_pdf(resultado, co2_transporte, co2_energia, co2_alimentacion)
        )
        btn_pdf.pack(pady=10)

    # Botón cerrar
        btn_cerrar = ttk.Button(ventana_res, text="Cerrar", command=ventana_res.destroy)
        btn_cerrar.pack(pady=10)

    def guardar_pdf(resultado=None, co2_transporte=None, co2_energia=None, co2_alimentacion=None):
        try:
             #Verificar que los datos existen
            if resultado is None or co2_transporte is None or co2_energia is None or co2_alimentacion is None:
                messagebox.showwarning("Atención", "Primero debes realizar un cálculo antes de guardar el PDF.")
                return
        # Crear PDF
            nombre_pdf = "resultado_huella.pdf"
            c = canvas.Canvas(nombre_pdf, pagesize=A4)
            width, height = A4  # Dimensiones de página

        # === LOGO SUPERIOR ===
            try:
                logo = ImageReader("logoB.png")  # Debe estar en la misma carpeta
                c.drawImage(logo, 50, height - 100, width=120, height=80, preserveAspectRatio=True)
            except:
                print("⚠ No se encontró logoB.png, se omitirá el logo.")

        # === TEXTO DEL RESULTADO ===
            c.setFont("Helvetica", 12)
            text_y = height - 140
            for linea in resultado.split("\n"):
                c.drawString(50, text_y, linea)
                text_y -= 15

        # === GRÁFICA DE BARRAS ===
            try:
                c.drawImage("grafica_barras_temp.png", 50, text_y - 250, width=250, height=180)
            except:
                print("⚠ No se encontró grafica_barras_temp.png")

        # === GRÁFICA DE PASTEL ===
            try:
                c.drawImage("grafica_pie_temp.png", 320, text_y - 250, width=250, height=180)
            except:
                print("⚠ No se encontró grafica_pie_temp.png")

        # === PIE DE PÁGINA ===
            fecha_actual = datetime.now().strftime("%d/%m/%Y - %H:%M")
            pie_texto = f"Sistema de Huella de Carbono - Daniel Cuno | {fecha_actual}"
            c.setFont("Helvetica", 10)
            c.drawString(50, 20, pie_texto)

        # Guardar PDF
            c.showPage()
            c.save()

            messagebox.showinfo("PDF Guardado", f"Archivo guardado como {nombre_pdf}")

        # === Abrir automáticamente el PDF ===
            webbrowser.open(nombre_pdf)

        except Exception as e:
            messagebox.showerror("Error al guardar PDF", str(e))

    def imprimir_pdf():
        pdf_path = os.path.abspath("resultado_huella.pdf")
        try:
            if sys.platform.startswith('win'):
                os.startfile(pdf_path, "print")
            elif sys.platform.startswith('darwin'):
                subprocess.run(["open", "-a", "Preview", pdf_path])
            else:
                subprocess.run(["lp", pdf_path])
            messagebox.showinfo("Imprimir", "Enviando PDF a la impresora predeterminada.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo imprimir el PDF: {e}")

    def mostrar_ventana():
        global ultimo_resultado, ultimo_co2_transporte, ultimo_co2_energia, ultimo_co2_alimentacion
    root = tk.Tk()
    centrar_ventana(root, 700, 300)  # Ajusta tamaño si lo deseas
    root.title("GSMA.SAC<Proyecto Huella de Carbono>")
    color_fondo = "#a0d8f1"
    color_fondo2 = "#7ec8f3"
    color_texto = "#000000"
    root.configure(bg=color_fondo)

    menubar = tk.Menu(root)
    filemenu = tk.Menu(menubar, tearoff=0)
    filemenu.add_command(label="Guardar PDF", command=lambda: guardar_pdf(ultimo_resultado, ultimo_co2_transporte, ultimo_co2_energia, ultimo_co2_alimentacion))
    filemenu.add_command(label="Imprimir", command=imprimir_pdf)
    filemenu.add_command(label="Salir", command=root.destroy)
    menubar.add_cascade(label="Archivo", menu=filemenu)
    root.config(menu=menubar)

    contenedor = tk.Frame(root, bg=color_fondo)
    contenedor.pack(padx=10, pady=10, fill="both", expand=True)

    frame = ttk.Frame(contenedor, padding=20)
    frame.grid(row=0, column=0, sticky="n")

    ttk.Label(frame, text="Km en coche por semana recorridos:").grid(row=0, column=0, sticky="w")
    entry_km = ttk.Entry(frame)
    entry_km.grid(row=0, column=1)
    label_val_km = tk.Label(frame, text="", font=("Arial", 14), bg=color_fondo)
    label_val_km.grid(row=0, column=2, padx=5)

    ttk.Label(frame, text="Tipo de combustible:").grid(row=1, column=0, sticky="w")
    combo_combustible = ttk.Combobox(frame, values=["Seleccione...", "gasolina", "diésel", "eléctrico"])
    combo_combustible.current(0)  # Mostrar "Seleccione..." por defecto
    combo_combustible.grid(row=1, column=1)
    label_val_combustible = tk.Label(frame, text="", font=("Arial", 14), bg=color_fondo)
    label_val_combustible.grid(row=1, column=2, padx=5)

    ttk.Label(frame, text="kWh consumidos al mes de energia:").grid(row=2, column=0, sticky="w")
    entry_kwh = ttk.Entry(frame)
    entry_kwh.grid(row=2, column=1)
    label_val_kwh = tk.Label(frame, text="", font=("Arial", 14), bg=color_fondo)
    label_val_kwh.grid(row=2, column=2, padx=5)

    ttk.Label(frame, text="Tipo de dieta:").grid(row=3, column=0, sticky="w")
    combo_dieta = ttk.Combobox(frame, values=["Seleccione...","carnívora", "mixta", "vegetariana", "vegana"])
    combo_dieta.current(0)  # Mostrar "Seleccione..." por defecto
    combo_dieta.grid(row=3, column=1)
    label_val_dieta = tk.Label(frame, text="", font=("Arial", 14), bg=color_fondo)
    label_val_dieta.grid(row=3, column=2, padx=5)

    # Imagen a la derecha
    try:
        img_logo2 = Image.open("huella.png")
        img_logo2 = img_logo2.resize((200, 200))
        logo2_tk = ImageTk.PhotoImage(img_logo2)
        label_logo2 = tk.Label(contenedor, image=logo2_tk, bg=color_fondo)
        label_logo2.grid(row=0, column=1, padx=20, sticky="n")
        root.logo2_tk = logo2_tk
    except:
        label_logo2 = tk.Label(contenedor, text="[LOGO]", bg=color_fondo, fg=color_texto)
        label_logo2.grid(row=0, column=1, padx=20, sticky="n")

    def validar_todos_los_campos(*args):
        km = entry_km.get()
        kwh = entry_kwh.get()
        combustible = combo_combustible.get()
        dieta = combo_dieta.get()

        km_valido = km.isdigit() and len(km) == 5
        kwh_valido = kwh.isdigit() and len(kwh) == 3
        combustible_valido = combustible in ["gasolina", "diésel", "eléctrico"]
        dieta_valida = dieta in ["carnívora", "mixta", "vegetariana", "vegana"]

        label_val_km.config(text="✅" if km_valido else "❌")
        label_val_kwh.config(text="✅" if kwh_valido else "❌")
        label_val_combustible.config(text="✅" if combustible_valido else "❌")
        label_val_dieta.config(text="✅" if dieta_valida else "❌")

        if km_valido and kwh_valido and combustible_valido and dieta_valida:
            btn_calcular.config(state="normal")
        else:
            btn_calcular.config(state="disabled")

    def calcular():
        global ultimo_resultado, ultimo_co2_transporte, ultimo_co2_energia, ultimo_co2_alimentacion
        co2_transporte, err1 = calcular_transporte(entry_km.get(), combo_combustible.get())
        co2_energia, err2 = calcular_energia(entry_kwh.get())
        co2_alimentacion, err3 = calcular_alimentacion(combo_dieta.get())
        if err1 or err2 or err3:
            messagebox.showerror("Error", f"{err1}\n{err2}\n{err3}")
            return
        total = co2_transporte + co2_energia + co2_alimentacion
        resultado = (
            f"CO2 por transporte: {co2_transporte:.2f} kg\n"
            f"CO2 por energía: {co2_energia:.2f} kg\n"
            f"CO2 por alimentación: {co2_alimentacion:.2f} kg\n"
            f"\n👉 Tu huella de carbono estimada es de: {total:.2f} kg de CO2 al año.\n"
        )
        if total > 10000:
            resultado += "⚠️ Alta huella de carbono. Considera reducir tu impacto."
        elif total > 5000:
            resultado += "ℹ️ Huella media. ¡Hay espacio para mejorar!"
        else:
            resultado += "✅ Buena huella de carbono. ¡Sigue así!"
        mostrar_resultado(resultado, co2_transporte, co2_energia, co2_alimentacion)
        ultimo_resultado = resultado
        ultimo_co2_transporte = co2_transporte
        ultimo_co2_energia = co2_energia
        ultimo_co2_alimentacion = co2_alimentacion
        return resultado

    # Cargar iconos para botones (como tienes ya)
    try:
        icono_guardar = Image.open("icono_guardar.png").resize((20,20))
        icono_guardar = ImageTk.PhotoImage(icono_guardar)
    except Exception:
        icono_guardar = None
    try:
        icono_imprimir = Image.open("icono_imprimir.png").resize((20,20))
        icono_imprimir = ImageTk.PhotoImage(icono_imprimir)
    except Exception:
        icono_imprimir = None
    try:
        icono_calcular = Image.open("icono_calcular.png").resize((20,20))
        icono_calcular = ImageTk.PhotoImage(icono_calcular)
    except Exception:
        icono_calcular = None
    try:
        icono_salir2 = Image.open("icono_salir.png").resize((20,20))
        icono_salir2 = ImageTk.PhotoImage(icono_salir2)
    except Exception:
        icono_salir2 = None

    btn_calcular = ttk.Button(frame, text=" Calcular Huella", image=icono_calcular, compound="left",
                              command=calcular, state="disabled")
    btn_calcular.grid(row=4, column=0, pady=10)

    btn_imprimir = ttk.Button(frame, text=" Imprimir PDF", image=icono_imprimir, compound="left",
                              command=imprimir_pdf)
    btn_imprimir.grid(row=5, column=1, pady=10)

    btn_salir2 = ttk.Button(frame, text=" Salir", image=icono_salir2, compound="left", command=root.destroy)
    btn_salir2.grid(row=4, column=1, pady=10)

    # Guardar referencias para que las imágenes no desaparezcan
    root.icono_guardar = icono_guardar
    root.icono_imprimir = icono_imprimir
    root.icono_calcular = icono_calcular
    root.icono_salir2 = icono_salir2

    # Vincular eventos para validar cuando se escribe o cambia combo
    entry_km.bind("<KeyRelease>", validar_todos_los_campos)
    entry_kwh.bind("<KeyRelease>", validar_todos_los_campos)
    combo_combustible.bind("<<ComboboxSelected>>", validar_todos_los_campos)
    combo_dieta.bind("<<ComboboxSelected>>", validar_todos_los_campos)

    # Validar inicialmente para actualizar íconos y estado botón
    validar_todos_los_campos()

    root.mainloop()

    ultimo_resultado = ""
    ultimo_co2_transporte = 0
    ultimo_co2_energia = 0
    ultimo_co2_alimentacion = 0
    mostrar_ventana()

# --- FIN SIMULADOR ---

def verificar_credenciales():
    usuario = entrada_usuario.get()
    contraseña = entrada_contraseña.get()
    if usuario in usuarios and usuarios[usuario] == contraseña:
        messagebox.showinfo("Éxito", "¡Inicio de sesión exitoso!")
        ventana.destroy()
        abrir_simulador()
    else:
        messagebox.showerror("Error", "Nombre de usuario o contraseña incorrectos.")
        entrada_usuario.delete(0, tk.END)
        entrada_contraseña.delete(0, tk.END)
        entrada_usuario.focus()

def salir():
    ventana.destroy()

# Ventana inicio de sesión
ventana = tk.Tk()
ventana.title("Inicio de Sesión")
color_fondo = "#a0d8f1"
color_fondo2 = "#7ec8f3"
color_texto = "#000000"
ventana.configure(bg=color_fondo)
centrar_ventana(ventana, 300, 350)
frame_entrada = tk.Frame(ventana, bg=color_fondo)
frame_entrada.pack(pady=15)

# Imagen arriba de las entradas
try:
    img_logo = Image.open("logo_inicio.png")
    img_logo = img_logo.resize((120, 120))
    logo_tk = ImageTk.PhotoImage(img_logo)
    label_logo = tk.Label(ventana, image=logo_tk, bg=color_fondo)
    label_logo.pack(pady=10)
    ventana.logo_tk = logo_tk
except Exception as e:
    label_logo = tk.Label(ventana, text="[LOGO]", bg=color_fondo, fg=color_texto)
    label_logo.pack(pady=10)

frame_entrada = tk.Frame(ventana, bg=color_fondo)
frame_entrada.pack(pady=15)

# Etiquetas y entradas
etiqueta_usuario = tk.Label(frame_entrada, text="Usuario:", bg=color_fondo, fg=color_texto)
etiqueta_usuario.grid(row=0, column=0, sticky="e", padx=5, pady=5)
entrada_usuario = tk.Entry(frame_entrada, bg=color_fondo2, fg=color_texto, insertbackground=color_texto)
entrada_usuario.grid(row=0, column=1, padx=5, pady=5)

etiqueta_contraseña = tk.Label(frame_entrada, text="Contraseña:", bg=color_fondo, fg=color_texto)
etiqueta_contraseña.grid(row=1, column=0, sticky="e", padx=5, pady=5)
entrada_contraseña = tk.Entry(frame_entrada, show="*", bg=color_fondo2, fg=color_texto, insertbackground=color_texto)
entrada_contraseña.grid(row=1, column=1, padx=5, pady=5)

# Función para cargar íconos de botones
def cargar_icono(ruta, tamaño=(20,20)):
    try:
        img = Image.open(ruta)
        img = img.resize(tamaño)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None
icono_ingresar = cargar_icono("icono_ingresar.png")
icono_salir = cargar_icono("icono_salir.png")
frame_botones = tk.Frame(ventana, bg=color_fondo)
frame_botones.pack(pady=10)
boton_ingresar = tk.Button(frame_botones, text=" Ingresar", image=icono_ingresar, compound="left",
                           command=verificar_credenciales, bg=color_fondo2, fg=color_texto)
boton_ingresar.grid(row=0, column=0, padx=10)
boton_salir = tk.Button(frame_botones, text=" Salir", image=icono_salir, compound="left",
                        command=salir, bg=color_fondo2, fg=color_texto)
boton_salir.grid(row=0, column=1, padx=10)

# Hacer que Enter llame a verificar_credenciales
entrada_usuario.bind("<Return>", lambda event: verificar_credenciales())
entrada_contraseña.bind("<Return>", lambda event: verificar_credenciales())
entrada_usuario.focus()
ventana.icono_ingresar = icono_ingresar
ventana.icono_salir = icono_salir

ventana.mainloop()
