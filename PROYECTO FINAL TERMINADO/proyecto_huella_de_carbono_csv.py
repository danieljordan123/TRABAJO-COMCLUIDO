import sys
import os
import subprocess
import webbrowser
import csv
from datetime import datetime

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QLineEdit, 
                            QPushButton, QComboBox, QVBoxLayout, QHBoxLayout, QGridLayout, 
                            QFrame, QTextEdit, QMessageBox, QMenu, QMenuBar, QTableWidget,
                            QTableWidgetItem, QDialog, QHeaderView)
from PyQt6.QtGui import QPixmap, QImage, QAction, QFont, QIcon
from PyQt6.QtCore import Qt, QSize

import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image

# Diccionario de usuarios (puedes cambiarlo)
usuarios = {"daniel": "71079206"}

# Nombre del archivo CSV para guardar los resultados
CSV_FILENAME = "historial_huella_carbono.csv"

# Función para centrar ventanas
def centrar_ventana(window, ancho=400, alto=300):
    screen_geometry = QApplication.primaryScreen().geometry()
    x = (screen_geometry.width() - ancho) // 2
    y = (screen_geometry.height() - alto) // 2
    window.setGeometry(x, y, ancho, alto)

# Función para guardar resultados en CSV
def guardar_en_csv(nombre, fecha, co2_transporte, co2_energia, co2_alimentacion, total):
    # Verificar si el archivo existe para determinar si añadir encabezados
    existe_archivo = os.path.isfile(CSV_FILENAME)
    
    with open(CSV_FILENAME, 'a', newline='', encoding='utf-8') as archivo_csv:
        escritor_csv = csv.writer(archivo_csv)
        
        # Escribir encabezados si el archivo es nuevo
        if not existe_archivo:
            escritor_csv.writerow(['Nombre', 'Fecha', 'CO2 Transporte (kg)', 'CO2 Energía (kg)', 
                                  'CO2 Alimentación (kg)', 'Total (kg)'])
        
        # Escribir datos
        escritor_csv.writerow([nombre, fecha, f"{co2_transporte:.2f}", f"{co2_energia:.2f}", 
                              f"{co2_alimentacion:.2f}", f"{total:.2f}"])

# Función para cargar resultados desde CSV
def cargar_desde_csv():
    datos = []
    if os.path.isfile(CSV_FILENAME):
        with open(CSV_FILENAME, 'r', newline='', encoding='utf-8') as archivo_csv:
            lector_csv = csv.reader(archivo_csv)
            # Saltar la fila de encabezados
            next(lector_csv, None)
            for fila in lector_csv:
                datos.append(fila)
    return datos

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

    class HistorialWindow(QDialog):
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setWindowTitle("Historial de Huellas de Carbono")
            self.setStyleSheet("background-color: #a0d8f1;")
            self.resize(800, 500)
            centrar_ventana(self, 800, 500)
            
            self.setup_ui()
            self.cargar_datos()
            
        def setup_ui(self):
            layout = QVBoxLayout()
            
            # Tabla para mostrar el historial
            self.tabla = QTableWidget()
            self.tabla.setColumnCount(6)
            self.tabla.setHorizontalHeaderLabels(['Nombre', 'Fecha', 'CO2 Transporte (kg)', 
                                                 'CO2 Energía (kg)', 'CO2 Alimentación (kg)', 'Total (kg)'])
            self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            self.tabla.setStyleSheet("background-color: #d4f0fb; color: black;")
            layout.addWidget(self.tabla)
            
            # Botones
            botones_layout = QHBoxLayout()
            
            # Botón para editar registro
            self.btn_editar = QPushButton("Editar Registro")
            self.btn_editar.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
            self.btn_editar.setIcon(QIcon("icono_guardar.png"))
            self.btn_editar.clicked.connect(self.editar_registro)
            botones_layout.addWidget(self.btn_editar)
            
            # Botón para eliminar registro
            self.btn_eliminar = QPushButton("Eliminar Registro")
            self.btn_eliminar.setStyleSheet("background-color: #F44336; color: white; padding: 10px; font-weight: bold;")
            self.btn_eliminar.setIcon(QIcon("icono_salir.png"))
            self.btn_eliminar.clicked.connect(self.eliminar_registro)
            botones_layout.addWidget(self.btn_eliminar)
            
            # Botón para generar gráfica comparativa
            btn_grafica = QPushButton("Generar Gráfica Comparativa")
            btn_grafica.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; font-weight: bold;")
            btn_grafica.setIcon(QIcon("icono_guardar.png"))
            btn_grafica.clicked.connect(self.generar_grafica_comparativa)
            botones_layout.addWidget(btn_grafica)
            
            # Botón para cerrar
            btn_cerrar = QPushButton("Cerrar")
            btn_cerrar.setStyleSheet("background-color: #607D8B; color: white; padding: 10px; font-weight: bold;")
            btn_cerrar.setIcon(QIcon("icono_salir.png"))
            btn_cerrar.clicked.connect(self.close)
            botones_layout.addWidget(btn_cerrar)
            
            layout.addLayout(botones_layout)
            
            self.setLayout(layout)
            
        def cargar_datos(self):
            datos = cargar_desde_csv()
            self.tabla.setRowCount(len(datos))
            
            for i, fila in enumerate(datos):
                for j, valor in enumerate(fila):
                    item = QTableWidgetItem(valor)
                    self.tabla.setItem(i, j, item)
                    
        def editar_registro(self):
            # Obtener fila seleccionada
            fila_seleccionada = self.tabla.currentRow()
            if fila_seleccionada < 0:
                QMessageBox.warning(self, "Selección requerida", "Por favor, seleccione un registro para editar.")
                return
                
            # Crear diálogo de edición
            dialog = QDialog(self)
            dialog.setWindowTitle("Editar Registro")
            dialog.setStyleSheet("background-color: #a0d8f1;")
            dialog.resize(400, 300)
            
            layout = QVBoxLayout()
            
            # Campos para editar
            form_layout = QGridLayout()
            
            # Nombre (no editable)
            form_layout.addWidget(QLabel("Nombre:"), 0, 0)
            nombre_edit = QLineEdit(self.tabla.item(fila_seleccionada, 0).text())
            nombre_edit.setReadOnly(True)
            form_layout.addWidget(nombre_edit, 0, 1)
            
            # Fecha (no editable)
            form_layout.addWidget(QLabel("Fecha:"), 1, 0)
            fecha_edit = QLineEdit(self.tabla.item(fila_seleccionada, 1).text())
            fecha_edit.setReadOnly(True)
            form_layout.addWidget(fecha_edit, 1, 1)
            
            # CO2 Transporte
            form_layout.addWidget(QLabel("CO2 Transporte (kg):"), 2, 0)
            transporte_edit = QLineEdit(self.tabla.item(fila_seleccionada, 2).text())
            form_layout.addWidget(transporte_edit, 2, 1)
            
            # CO2 Energía
            form_layout.addWidget(QLabel("CO2 Energía (kg):"), 3, 0)
            energia_edit = QLineEdit(self.tabla.item(fila_seleccionada, 3).text())
            form_layout.addWidget(energia_edit, 3, 1)
            
            # CO2 Alimentación
            form_layout.addWidget(QLabel("CO2 Alimentación (kg):"), 4, 0)
            alimentacion_edit = QLineEdit(self.tabla.item(fila_seleccionada, 4).text())
            form_layout.addWidget(alimentacion_edit, 4, 1)
            
            layout.addLayout(form_layout)
            
            # Botones
            botones_layout = QHBoxLayout()
            
            # Botón guardar
            btn_guardar = QPushButton("Guardar Cambios")
            btn_guardar.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
            btn_guardar.setIcon(QIcon("icono_guardar.png"))
            btn_guardar.clicked.connect(lambda: self.guardar_edicion(
                dialog,
                fila_seleccionada,
                nombre_edit.text(),
                fecha_edit.text(),
                transporte_edit.text(),
                energia_edit.text(),
                alimentacion_edit.text()
            ))
            botones_layout.addWidget(btn_guardar)
            
            # Botón cancelar
            btn_cancelar = QPushButton("Cancelar")
            btn_cancelar.setStyleSheet("background-color: #F44336; color: white; padding: 10px;")
            btn_cancelar.setIcon(QIcon("icono_salir.png"))
            btn_cancelar.clicked.connect(dialog.reject)
            botones_layout.addWidget(btn_cancelar)
            
            layout.addLayout(botones_layout)
            dialog.setLayout(layout)
            
            dialog.exec()
            
        def guardar_edicion(self, dialog, fila, nombre, fecha, transporte, energia, alimentacion):
            try:
                # Convertir a float para validar
                co2_transporte = float(transporte)
                co2_energia = float(energia)
                co2_alimentacion = float(alimentacion)
                
                # Calcular total
                total = co2_transporte + co2_energia + co2_alimentacion
                
                # Actualizar tabla
                self.tabla.item(fila, 2).setText(f"{co2_transporte:.2f}")
                self.tabla.item(fila, 3).setText(f"{co2_energia:.2f}")
                self.tabla.item(fila, 4).setText(f"{co2_alimentacion:.2f}")
                self.tabla.item(fila, 5).setText(f"{total:.2f}")
                
                # Actualizar CSV
                self.actualizar_csv()
                
                QMessageBox.information(self, "Éxito", "Registro actualizado correctamente.")
                dialog.accept()
            except ValueError:
                QMessageBox.critical(self, "Error", "Por favor, ingrese valores numéricos válidos.")
                
        def eliminar_registro(self):
            fila_seleccionada = self.tabla.currentRow()
            if fila_seleccionada < 0:
                QMessageBox.warning(self, "Selección requerida", "Por favor, seleccione un registro para eliminar.")
                return
                
            confirmacion = QMessageBox.question(
                self,
                "Confirmar eliminación",
                "¿Está seguro de que desea eliminar este registro? Esta acción no se puede deshacer.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if confirmacion == QMessageBox.StandardButton.Yes:
                self.tabla.removeRow(fila_seleccionada)
                self.actualizar_csv()
                QMessageBox.information(self, "Éxito", "Registro eliminado correctamente.")
                
        def actualizar_csv(self):
            # Obtener todos los datos de la tabla
            filas = self.tabla.rowCount()
            columnas = self.tabla.columnCount()
            datos = []
            
            for i in range(filas):
                fila = []
                for j in range(columnas):
                    fila.append(self.tabla.item(i, j).text())
                datos.append(fila)
                
            # Escribir encabezados y datos al CSV
            with open(CSV_FILENAME, 'w', newline='', encoding='utf-8') as archivo_csv:
                escritor_csv = csv.writer(archivo_csv)
                escritor_csv.writerow(['Nombre', 'Fecha', 'CO2 Transporte (kg)', 'CO2 Energía (kg)', 
                                      'CO2 Alimentación (kg)', 'Total (kg)'])
                for fila in datos:
                    escritor_csv.writerow(fila)
        
        def generar_grafica_comparativa(self):
            datos = cargar_desde_csv()
            if not datos:
                QMessageBox.warning(self, "Sin datos", "No hay datos históricos para generar una gráfica.")
                return
                
            # Obtener los últimos 5 registros (o menos si hay menos de 5)
            ultimos_registros = datos[-5:] if len(datos) > 5 else datos
            
            nombres = [registro[0] for registro in ultimos_registros]
            fechas = [registro[1] for registro in ultimos_registros]
            totales = [float(registro[5]) for registro in ultimos_registros]
            
            # Crear etiquetas combinando nombre y fecha
            etiquetas = [f"{n} ({f})" for n, f in zip(nombres, fechas)]
            
            # Generar gráfica
            plt.figure(figsize=(10, 6))
            plt.bar(etiquetas, totales)
            plt.title('Comparativa de Huellas de Carbono')
            plt.ylabel('CO2 Total (kg)')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Guardar y mostrar
            plt.savefig("comparativa_huella.png")
            plt.close()
            
            # Mostrar la imagen en una ventana
            self.mostrar_grafica_comparativa()
            
        def mostrar_grafica_comparativa(self):
            dialog = QDialog(self)
            dialog.setWindowTitle("Gráfica Comparativa")
            dialog.setStyleSheet("background-color: #a0d8f1;")
            dialog.resize(800, 600)
            
            layout = QVBoxLayout()
            
            # Mostrar la imagen
            label = QLabel()
            pixmap = QPixmap("comparativa_huella.png")
            label.setPixmap(pixmap)
            layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignCenter)
            
            # Botón cerrar
            btn_cerrar = QPushButton("Cerrar")
            btn_cerrar.clicked.connect(dialog.close)
            layout.addWidget(btn_cerrar, alignment=Qt.AlignmentFlag.AlignCenter)
            
            dialog.setLayout(layout)
            dialog.exec()

    class ResultadoWindow(QWidget):
        def __init__(self, resultado, co2_transporte, co2_energia, co2_alimentacion, nombre_usuario):
            super().__init__()
            self.resultado = resultado
            self.co2_transporte = co2_transporte
            self.co2_energia = co2_energia
            self.co2_alimentacion = co2_alimentacion
            self.nombre_usuario = nombre_usuario
            self.total = co2_transporte + co2_energia + co2_alimentacion
            
            self.setWindowTitle("Resultado de la Huella de Carbono")
            self.setStyleSheet("background-color: #a0d8f1;")
            self.resize(650, 850)
            centrar_ventana(self, 650, 850)
            
            self.setup_ui()
            
            # Guardar automáticamente en CSV
            self.guardar_resultado_csv()
            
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
            
            # Botones
            botones_layout = QHBoxLayout()
            
            # --- BOTÓN GUARDAR PDF ---
            btn_pdf = QPushButton("Guardar PDF")
            btn_pdf.setStyleSheet("background-color: #009688; color: white; padding: 10px;")
            btn_pdf.setIcon(QIcon("icono_guardar.png"))
            btn_pdf.clicked.connect(lambda: guardar_pdf(self.resultado, self.co2_transporte, 
                                                      self.co2_energia, self.co2_alimentacion))
            botones_layout.addWidget(btn_pdf)
            
            # Botón cerrar
            btn_cerrar = QPushButton("Cerrar")
            btn_cerrar.setStyleSheet("background-color: #607D8B; color: white; padding: 10px;")
            btn_cerrar.setIcon(QIcon("icono_salir.png"))
            btn_cerrar.clicked.connect(self.close)
            botones_layout.addWidget(btn_cerrar)
            
            layout.addLayout(botones_layout)
            
            self.setLayout(layout)
            
        def guardar_resultado_csv(self):
            fecha_actual = datetime.now().strftime("%d/%m/%Y - %H:%M")
            guardar_en_csv(self.nombre_usuario, fecha_actual, self.co2_transporte, 
                          self.co2_energia, self.co2_alimentacion, self.total)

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
        def __init__(self, nombre_usuario):
            super().__init__()
            
            self.nombre_usuario = nombre_usuario
            self.ultimo_resultado = ""
            self.ultimo_co2_transporte = 0
            self.ultimo_co2_energia = 0
            self.ultimo_co2_alimentacion = 0
            
            self.setWindowTitle(f"GSMA.SAC<Proyecto Huella de Carbono> - Usuario: {nombre_usuario}")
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
            
            # Menú de historial
            historial_menu = menubar.addMenu("Historial")
            historial_menu.setStyleSheet("background-color: #a0d8f1; color: #000000;")
            
            ver_historial_action = QAction(QIcon("icono_guardar.png"), "Ver Historial", self)
            ver_historial_action.triggered.connect(self.abrir_historial)
            historial_menu.addAction(ver_historial_action)
            
            # Acción para generar gráfica comparativa
            grafica_action = QAction("Generar Gráfica Comparativa", self)
            grafica_action.triggered.connect(lambda: self.abrir_historial_y_grafica())
            historial_menu.addAction(grafica_action)
            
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
            botones_layout = QHBoxLayout()
            
            # Botón calcular
            self.btn_calcular = QPushButton("Calcular Huella de Carbono")
            self.btn_calcular.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
            self.btn_calcular.setIcon(QIcon("icono_calcular.png"))
            self.btn_calcular.setEnabled(False)
            self.btn_calcular.clicked.connect(self.calcular)
            botones_layout.addWidget(self.btn_calcular)
            
            # Botón historial
            self.btn_historial = QPushButton("Ver Historial")
            self.btn_historial.clicked.connect(self.abrir_historial)
            try:
                icono_historial = QIcon("icono_guardar.png")  # Reutilizamos un icono existente
                self.btn_historial.setIcon(icono_historial)
            except:
                pass
            self.btn_historial.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
            botones_layout.addWidget(self.btn_historial)
            
            # Botón salir
            self.btn_salir = QPushButton("Salir")
            self.btn_salir.setStyleSheet("background-color: #F44336; color: white; padding: 10px;")
            self.btn_salir.setIcon(QIcon("icono_salir.png"))
            self.btn_salir.clicked.connect(self.close)
            botones_layout.addWidget(self.btn_salir)
            
            # Botón backup
            self.btn_backup = QPushButton("Backup del Código")
            self.btn_backup.setStyleSheet("background-color: #FF9800; color: white; padding: 10px;")
            self.btn_backup.setIcon(QIcon("icono_guardar.png"))
            self.btn_backup.clicked.connect(self.hacer_backup)
            frame_layout.addWidget(self.btn_backup, 6, 0, 1, 3)
            
            frame_layout.addLayout(botones_layout, 4, 0, 1, 3)
            
            # Botón imprimir
            self.btn_imprimir = QPushButton("Imprimir PDF")
            self.btn_imprimir.setStyleSheet("background-color: #9C27B0; color: white; padding: 10px;")
            self.btn_imprimir.setIcon(QIcon("icono_imprimir.png"))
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
            self.resultado_window = ResultadoWindow(resultado, co2_transporte, co2_energia, 
                                                   co2_alimentacion, self.nombre_usuario)
            self.resultado_window.show()
            
            return resultado
            
        def abrir_historial(self):
            historial_window = HistorialWindow(self)
            historial_window.exec()
            
        def abrir_historial_y_grafica(self):
            historial_window = HistorialWindow(self)
            historial_window.exec()
            historial_window.generar_grafica_comparativa()
            
        def hacer_backup(self):
            import shutil
            import datetime
            
            # Crear nombre de carpeta con fecha y hora
            fecha_hora = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            carpeta_backup = f"backup_{fecha_hora}"
            
            # Crear la carpeta de backup
            try:
                os.makedirs(carpeta_backup, exist_ok=True)
                
                # Copiar todos los archivos .py
                archivos_py = [f for f in os.listdir() if f.endswith('.py')]
                for archivo in archivos_py:
                    shutil.copy2(archivo, os.path.join(carpeta_backup, archivo))
                
                # Copiar archivos de recursos
                archivos_recursos = [f for f in os.listdir() if f.endswith(('.png', '.jpg', '.ico', '.csv'))]
                for archivo in archivos_recursos:
                    shutil.copy2(archivo, os.path.join(carpeta_backup, archivo))
                
                QMessageBox.information(self, "Backup Completado", 
                                      f"Se ha creado un backup de todos los archivos del proyecto en la carpeta:\n{carpeta_backup}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo crear el backup: {str(e)}")
    
    app = QApplication.instance() or QApplication(sys.argv)
    simulador = SimuladorApp(LoginWindow.usuario_actual)
    simulador.show()
    app.exec()

# --- FIN SIMULADOR ---

class LoginWindow(QWidget):
    usuario_actual = ""
    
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
        
        # Contenedor para campo de contraseña y botón mostrar/ocultar
        contenedor_contraseña = QWidget()
        layout_contraseña = QHBoxLayout(contenedor_contraseña)
        layout_contraseña.setContentsMargins(0, 0, 0, 0)
        layout_contraseña.setSpacing(5)
        
        # Campo de contraseña
        self.entrada_contraseña = QLineEdit()
        self.entrada_contraseña.setEchoMode(QLineEdit.EchoMode.Password)
        self.entrada_contraseña.setStyleSheet("background-color: #7ec8f3; color: #000000;")
        layout_contraseña.addWidget(self.entrada_contraseña)
        
        # Botón mostrar/ocultar contraseña
        self.boton_mostrar_contraseña = QPushButton()
        try:
            self.boton_mostrar_contraseña.setIcon(QIcon("icono_ver.png"))
        except:
            self.boton_mostrar_contraseña.setText("👁️")
        self.boton_mostrar_contraseña.setStyleSheet("background-color: #7ec8f3; color: #000000; padding: 2px;")
        self.boton_mostrar_contraseña.setFixedSize(30, 30)
        self.boton_mostrar_contraseña.setToolTip("Mostrar/Ocultar contraseña")
        self.boton_mostrar_contraseña.clicked.connect(self.alternar_visibilidad_contraseña)
        layout_contraseña.addWidget(self.boton_mostrar_contraseña)
        
        frame_layout.addWidget(contenedor_contraseña, 1, 1)
        
        layout.addWidget(frame_entrada)
        
        # Botones
        botones_layout = QHBoxLayout()
        
        # Cargar iconos
        try:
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
        
    def alternar_visibilidad_contraseña(self):
        # Alternar entre mostrar y ocultar la contraseña
        if self.entrada_contraseña.echoMode() == QLineEdit.EchoMode.Password:
            self.entrada_contraseña.setEchoMode(QLineEdit.EchoMode.Normal)
            self.boton_mostrar_contraseña.setIcon(QIcon("icono_ocultar.png"))
            self.boton_mostrar_contraseña.setToolTip("Ocultar contraseña")
        else:
            self.entrada_contraseña.setEchoMode(QLineEdit.EchoMode.Password)
            self.boton_mostrar_contraseña.setIcon(QIcon("icono_ver.png"))
            self.boton_mostrar_contraseña.setToolTip("Mostrar contraseña")
    
    def verificar_credenciales(self):
        usuario = self.entrada_usuario.text()
        contraseña = self.entrada_contraseña.text()
        
        if usuario in usuarios and usuarios[usuario] == contraseña:
            LoginWindow.usuario_actual = usuario
            self.close()
            abrir_simulador()
        else:
            QMessageBox.critical(self, "Error", "Usuario o contraseña incorrectos")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login = LoginWindow()
    login.show()
    sys.exit(app.exec())