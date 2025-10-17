import sys
import os
import subprocess
import webbrowser
from datetime import datetime

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QLineEdit, 
                            QPushButton, QComboBox, QVBoxLayout, QHBoxLayout, QGridLayout, 
                            QFrame, QTextEdit, QMessageBox, QMenu, QMenuBar)
from PyQt6.QtGui import QPixmap, QImage, QAction, QFont
from PyQt6.QtCore import Qt, QSize

import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image

# Diccionario de usuarios (puedes cambiarlo)
usuarios = {"daniel": "71079206"}

# Función para centrar ventanas
def centrar_ventana(window, ancho=400, alto=300):
    screen_geometry = QApplication.primaryScreen().geometry()
    x = (screen_geometry.width() - ancho) // 2
    y = (screen_geometry.height() - alto) // 2
    window.setGeometry(x, y, ancho, alto)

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

    class ResultadoWindow(QWidget):
        def __init__(self, resultado, co2_transporte, co2_energia, co2_alimentacion):
            super().__init__()
            self.resultado = resultado
            self.co2_transporte = co2_transporte
            self.co2_energia = co2_energia
            self.co2_alimentacion = co2_alimentacion
            
            self.setWindowTitle("Resultado de la Huella de Carbono")
            self.setStyleSheet("background-color: #a0d8f1;")
            self.resize(650, 850)
            centrar_ventana(self, 650, 850)
            
            self.setup_ui()
            
        def setup_ui(self):
            layout = QVBoxLayout()
            
            # Mostrar texto del resultado
            text_edit = QTextEdit()
            text_edit.setStyleSheet("background-color: #d4f0fb; color: black;")
            text_edit.setPlainText(self.resultado)
            text_edit.setReadOnly(True)
            layout.addWidget(text_edit)
            
            categorias = ['Transporte', 'Energía', 'Alimentación']
            valores = [self.co2_transporte, self.co2_energia, self.co2_alimentacion]
            
            # --- GRÁFICA DE BARRAS ---
            plt.figure(figsize=(4, 3))
            plt.bar(categorias, valores)
            plt.tight_layout()
            grafica_barras = "grafica_barras_temp.png"
            plt.savefig(grafica_barras)
            plt.close()
            
            img_barras = QPixmap(grafica_barras).scaled(350, 250, Qt.AspectRatioMode.KeepAspectRatio)
            label_barras = QLabel()
            label_barras.setPixmap(img_barras)
            label_barras.setStyleSheet("background-color: #a0d8f1;")
            layout.addWidget(label_barras, alignment=Qt.AlignmentFlag.AlignCenter)
            
            # --- GRÁFICA DE PASTEL ---
            plt.figure(figsize=(4, 3))
            plt.pie(valores, labels=categorias, autopct='%1.1f%%', startangle=90)
            plt.tight_layout()
            grafica_pie = "grafica_pie_temp.png"
            plt.savefig(grafica_pie)
            plt.close()
            
            img_pie = QPixmap(grafica_pie).scaled(350, 250, Qt.AspectRatioMode.KeepAspectRatio)
            label_pie = QLabel()
            label_pie.setPixmap(img_pie)
            label_pie.setStyleSheet("background-color: #a0d8f1;")
            layout.addWidget(label_pie, alignment=Qt.AlignmentFlag.AlignCenter)
            
            # --- BOTÓN GUARDAR PDF ---
            btn_pdf = QPushButton("Guardar PDF")
            btn_pdf.clicked.connect(lambda: guardar_pdf(self.resultado, self.co2_transporte, self.co2_energia, self.co2_alimentacion))
            layout.addWidget(btn_pdf)
            
            # Botón cerrar
            btn_cerrar = QPushButton("Cerrar")
            btn_cerrar.clicked.connect(self.close)
            layout.addWidget(btn_cerrar)
            
            self.setLayout(layout)

    def guardar_pdf(resultado=None, co2_transporte=None, co2_energia=None, co2_alimentacion=None):
        try:
            # Verificar que los datos existen
            if resultado is None or co2_transporte is None or co2_energia is None or co2_alimentacion is None:
                QMessageBox.warning(None, "Atención", "Primero debes realizar un cálculo antes de guardar el PDF.")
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
            
            QMessageBox.information(None, "PDF Guardado", f"Archivo guardado como {nombre_pdf}")
            
            # === Abrir automáticamente el PDF ===
            webbrowser.open(nombre_pdf)
            
        except Exception as e:
            QMessageBox.critical(None, "Error al guardar PDF", str(e))

    def imprimir_pdf():
        pdf_path = os.path.abspath("resultado_huella.pdf")
        try:
            if sys.platform.startswith('win'):
                os.startfile(pdf_path, "print")
            elif sys.platform.startswith('darwin'):
                subprocess.run(["open", "-a", "Preview", pdf_path])
            else:
                subprocess.run(["lp", pdf_path])
            QMessageBox.information(None, "Imprimir", "Enviando PDF a la impresora predeterminada.")
        except Exception as e:
            QMessageBox.critical(None, "Error", f"No se pudo imprimir el PDF: {e}")

    class SimuladorApp(QMainWindow):
        def __init__(self):
            super().__init__()
            
            self.ultimo_resultado = ""
            self.ultimo_co2_transporte = 0
            self.ultimo_co2_energia = 0
            self.ultimo_co2_alimentacion = 0
            
            self.setWindowTitle("GSMA.SAC<Proyecto Huella de Carbono>")
            self.setStyleSheet("background-color: #a0d8f1;")
            self.resize(700, 300)
            centrar_ventana(self, 700, 300)
            
            self.setup_ui()
            
        def setup_ui(self):
            # Crear menú
            menubar = self.menuBar()
            file_menu = menubar.addMenu("Archivo")
            
            guardar_action = QAction("Guardar PDF", self)
            guardar_action.triggered.connect(lambda: guardar_pdf(self.ultimo_resultado, 
                                                               self.ultimo_co2_transporte, 
                                                               self.ultimo_co2_energia, 
                                                               self.ultimo_co2_alimentacion))
            file_menu.addAction(guardar_action)
            
            imprimir_action = QAction("Imprimir", self)
            imprimir_action.triggered.connect(imprimir_pdf)
            file_menu.addAction(imprimir_action)
            
            salir_action = QAction("Salir", self)
            salir_action.triggered.connect(self.close)
            file_menu.addAction(salir_action)
            
            # Widget central
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            
            # Layout principal
            main_layout = QHBoxLayout(central_widget)
            
            # Frame para los controles
            frame = QFrame()
            frame.setFrameShape(QFrame.Shape.StyledPanel)
            frame_layout = QGridLayout(frame)
            
            # Km en coche
            frame_layout.addWidget(QLabel("Km en coche por semana recorridos:"), 0, 0)
            self.entry_km = QLineEdit()
            frame_layout.addWidget(self.entry_km, 0, 1)
            self.label_val_km = QLabel("")
            self.label_val_km.setStyleSheet("font-size: 14pt;")
            frame_layout.addWidget(self.label_val_km, 0, 2)
            
            # Tipo de combustible
            frame_layout.addWidget(QLabel("Tipo de combustible:"), 1, 0)
            self.combo_combustible = QComboBox()
            self.combo_combustible.addItems(["Seleccione...", "gasolina", "diésel", "eléctrico"])
            frame_layout.addWidget(self.combo_combustible, 1, 1)
            self.label_val_combustible = QLabel("")
            self.label_val_combustible.setStyleSheet("font-size: 14pt;")
            frame_layout.addWidget(self.label_val_combustible, 1, 2)
            
            # kWh consumidos
            frame_layout.addWidget(QLabel("kWh consumidos al mes de energia:"), 2, 0)
            self.entry_kwh = QLineEdit()
            frame_layout.addWidget(self.entry_kwh, 2, 1)
            self.label_val_kwh = QLabel("")
            self.label_val_kwh.setStyleSheet("font-size: 14pt;")
            frame_layout.addWidget(self.label_val_kwh, 2, 2)
            
            # Tipo de dieta
            frame_layout.addWidget(QLabel("Tipo de dieta:"), 3, 0)
            self.combo_dieta = QComboBox()
            self.combo_dieta.addItems(["Seleccione...", "carnívora", "mixta", "vegetariana", "vegana"])
            frame_layout.addWidget(self.combo_dieta, 3, 1)
            self.label_val_dieta = QLabel("")
            self.label_val_dieta.setStyleSheet("font-size: 14pt;")
            frame_layout.addWidget(self.label_val_dieta, 3, 2)
            
            # Botones
            self.btn_calcular = QPushButton("Calcular Huella")
            self.btn_calcular.setEnabled(False)
            self.btn_calcular.clicked.connect(self.calcular)
            frame_layout.addWidget(self.btn_calcular, 4, 0)
            
            self.btn_salir = QPushButton("Salir")
            self.btn_salir.clicked.connect(self.close)
            frame_layout.addWidget(self.btn_salir, 4, 1)
            
            self.btn_imprimir = QPushButton("Imprimir PDF")
            self.btn_imprimir.clicked.connect(imprimir_pdf)
            frame_layout.addWidget(self.btn_imprimir, 5, 1)
            
            main_layout.addWidget(frame)
            
            # Imagen a la derecha
            try:
                pixmap = QPixmap("huella.png").scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio)
                label_logo = QLabel()
                label_logo.setPixmap(pixmap)
                label_logo.setStyleSheet("background-color: #a0d8f1;")
                main_layout.addWidget(label_logo)
            except:
                label_logo = QLabel("[LOGO]")
                label_logo.setStyleSheet("background-color: #a0d8f1; color: #000000;")
                main_layout.addWidget(label_logo)
            
            # Conectar eventos para validación
            self.entry_km.textChanged.connect(self.validar_todos_los_campos)
            self.entry_kwh.textChanged.connect(self.validar_todos_los_campos)
            self.combo_combustible.currentIndexChanged.connect(self.validar_todos_los_campos)
            self.combo_dieta.currentIndexChanged.connect(self.validar_todos_los_campos)
            
            # Validar inicialmente
            self.validar_todos_los_campos()
            
        def validar_todos_los_campos(self):
            km = self.entry_km.text()
            kwh = self.entry_kwh.text()
            combustible = self.combo_combustible.currentText()
            dieta = self.combo_dieta.currentText()
            
            km_valido = km.isdigit() and len(km) == 5
            kwh_valido = kwh.isdigit() and len(kwh) == 3
            combustible_valido = combustible in ["gasolina", "diésel", "eléctrico"]
            dieta_valida = dieta in ["carnívora", "mixta", "vegetariana", "vegana"]
            
            self.label_val_km.setText("✅" if km_valido else "❌")
            self.label_val_kwh.setText("✅" if kwh_valido else "❌")
            self.label_val_combustible.setText("✅" if combustible_valido else "❌")
            self.label_val_dieta.setText("✅" if dieta_valida else "❌")
            
            if km_valido and kwh_valido and combustible_valido and dieta_valida:
                self.btn_calcular.setEnabled(True)
            else:
                self.btn_calcular.setEnabled(False)
                
        def calcular(self):
            co2_transporte, err1 = calcular_transporte(self.entry_km.text(), self.combo_combustible.currentText())
            co2_energia, err2 = calcular_energia(self.entry_kwh.text())
            co2_alimentacion, err3 = calcular_alimentacion(self.combo_dieta.currentText())
            
            if err1 or err2 or err3:
                QMessageBox.critical(self, "Error", f"{err1}\n{err2}\n{err3}")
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
                
            self.ultimo_resultado = resultado
            self.ultimo_co2_transporte = co2_transporte
            self.ultimo_co2_energia = co2_energia
            self.ultimo_co2_alimentacion = co2_alimentacion
            
            # Mostrar ventana de resultados
            self.resultado_window = ResultadoWindow(resultado, co2_transporte, co2_energia, co2_alimentacion)
            self.resultado_window.show()
            
            return resultado
    
    app = QApplication.instance() or QApplication(sys.argv)
    simulador = SimuladorApp()
    simulador.show()
    app.exec()

# --- FIN SIMULADOR ---

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Inicio de Sesión")
        self.setStyleSheet("background-color: #a0d8f1;")
        self.resize(300, 350)
        centrar_ventana(self, 300, 350)
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Imagen arriba de las entradas
        try:
            pixmap = QPixmap("logo_inicio.png").scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio)
            label_logo = QLabel()
            label_logo.setPixmap(pixmap)
            label_logo.setStyleSheet("background-color: #a0d8f1;")
            layout.addWidget(label_logo, alignment=Qt.AlignmentFlag.AlignCenter)
        except:
            label_logo = QLabel("[LOGO]")
            label_logo.setStyleSheet("background-color: #a0d8f1; color: #000000;")
            layout.addWidget(label_logo, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Frame para entradas
        frame_entrada = QFrame()
        frame_entrada.setStyleSheet("background-color: #a0d8f1;")
        frame_layout = QGridLayout(frame_entrada)
        
        # Usuario
        frame_layout.addWidget(QLabel("Usuario:"), 0, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.entrada_usuario = QLineEdit()
        self.entrada_usuario.setStyleSheet("background-color: #7ec8f3; color: #000000;")
        frame_layout.addWidget(self.entrada_usuario, 0, 1)
        
        # Contraseña
        frame_layout.addWidget(QLabel("Contraseña:"), 1, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.entrada_contraseña = QLineEdit()
        self.entrada_contraseña.setEchoMode(QLineEdit.EchoMode.Password)
        self.entrada_contraseña.setStyleSheet("background-color: #7ec8f3; color: #000000;")
        frame_layout.addWidget(self.entrada_contraseña, 1, 1)
        
        layout.addWidget(frame_entrada)
        
        # Botones
        botones_layout = QHBoxLayout()
        
        # Cargar iconos
        try:
            from PyQt6.QtGui import QIcon
            icono_ingresar = QIcon("icono_ingresar.png")
            icono_salir = QIcon("icono_salir.png")
        except:
            icono_ingresar = None
            icono_salir = None
        
        # Botón ingresar
        self.boton_ingresar = QPushButton("Ingresar")
        if icono_ingresar:
            self.boton_ingresar.setIcon(icono_ingresar)
        self.boton_ingresar.setStyleSheet("background-color: #7ec8f3; color: #000000;")
        self.boton_ingresar.clicked.connect(self.verificar_credenciales)
        botones_layout.addWidget(self.boton_ingresar)
        
        # Botón salir
        self.boton_salir = QPushButton("Salir")
        if icono_salir:
            self.boton_salir.setIcon(icono_salir)
        self.boton_salir.setStyleSheet("background-color: #7ec8f3; color: #000000;")
        self.boton_salir.clicked.connect(self.close)
        botones_layout.addWidget(self.boton_salir)
        
        layout.addLayout(botones_layout)
        
        self.setLayout(layout)
        
        # Conectar eventos de Enter
        self.entrada_usuario.returnPressed.connect(self.verificar_credenciales)
        self.entrada_contraseña.returnPressed.connect(self.verificar_credenciales)
        
        # Establecer foco inicial
        self.entrada_usuario.setFocus()
        
    def verificar_credenciales(self):
        usuario = self.entrada_usuario.text()
        contraseña = self.entrada_contraseña.text()
        
        if usuario in usuarios and usuarios[usuario] == contraseña:
            QMessageBox.information(self, "Éxito", "¡Inicio de sesión exitoso!")
            self.close()
            abrir_simulador()
        else:
            QMessageBox.critical(self, "Error", "Nombre de usuario o contraseña incorrectos.")
            self.entrada_usuario.clear()
            self.entrada_contraseña.clear()
            self.entrada_usuario.setFocus()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login = LoginWindow()
    login.show()
    sys.exit(app.exec())