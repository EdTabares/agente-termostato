"""
========================================================================
AGENTE TERMOSTATO INTELIGENTE
========================================================================
Autor: Estudiante - Taller de Inteligencia Artificial
Institución: Politécnico Colombiano Jaime Isaza Cadavid
Descripción: Agente reactivo simple para control automático de 
             temperatura ambiental mediante calefacción/A-C
========================================================================
"""

import tkinter as tk
from tkinter import ttk
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import time

# ========================================================================
# CLASE: AGENTE TERMOSTATO INTELIGENTE
# ========================================================================

class AgenteTermostato:
    """
    Agente inteligente que controla temperatura ambiental.
    
    Arquitectura: Reactiva simple (percepción → acción directa)
    Sensores: Temperatura actual, temperatura deseada, presencia
    Actuadores: Calefacción ON/OFF, Aire Acondicionado ON/OFF
    """
    
    def __init__(self, temp_inicial=20.0, temp_deseada=22.0):
        """
        Inicializa el agente termostato.
        
        Args:
            temp_inicial (float): Temperatura inicial del ambiente (°C)
            temp_deseada (float): Temperatura objetivo a mantener (°C)
        """
        # ===== ESTADO INTERNO DEL AGENTE =====
        self.temp_actual = temp_inicial
        self.temp_deseada = temp_deseada
        self.presencia_detectada = True  # Simula sensor PIR
        
        # ===== ESTADO DE ACTUADORES =====
        self.calefaccion_activa = False
        self.aire_acondicionado_activo = False
        
        # ===== PARÁMETROS DE CONTROL =====
        self.umbral_tolerancia = 1.0  # ±1°C de tolerancia
        self.tasa_calentamiento = 0.5  # °C por ciclo
        self.tasa_enfriamiento = 0.5   # °C por ciclo
        self.perdida_termica_natural = 0.1  # Pérdida/ganancia aleatoria
        
        # ===== MÉTRICAS DE RENDIMIENTO =====
        self.tiempo_en_rango = 0
        self.tiempo_total = 0
        self.ciclos_on_off = 0
        self.consumo_energetico = 0.0  # kWh estimado
        self.historial_temperatura = []
        self.historial_tiempo = []
        
    def percibir(self):
        """
        SENSOR: Percibe el estado actual del entorno.
        
        Returns:
            dict: Diccionario con percepciones actuales
        """
        percepciones = {
            'temperatura_actual': round(self.temp_actual, 1),
            'temperatura_deseada': self.temp_deseada,
            'presencia': self.presencia_detectada,
            'hora': datetime.now().strftime("%H:%M:%S")
        }
        return percepciones
    
    def razonar_y_actuar(self, percepciones):
        """
        CEREBRO DEL AGENTE: Función de mapeo percepción → acción.
        Implementa tabla de percepciones-acciones.
        
        Args:
            percepciones (dict): Estado percibido del entorno
            
        Returns:
            str: Descripción de la acción ejecutada
        """
        temp_actual = percepciones['temperatura_actual']
        temp_deseada = percepciones['temperatura_deseada']
        presencia = percepciones['presencia']
        
        diferencia = temp_deseada - temp_actual
        estado_anterior_calefaccion = self.calefaccion_activa
        estado_anterior_ac = self.aire_acondicionado_activo
        
        # ===== REGLA 1: SIN PRESENCIA → MODO ECO =====
        if not presencia:
            self.calefaccion_activa = False
            self.aire_acondicionado_activo = False
            accion = "🌙 MODO ECO: Todos los sistemas apagados (sin presencia detectada)"
        
        # ===== REGLA 2: HACE MUCHO FRÍO → CALENTAR =====
        elif diferencia > self.umbral_tolerancia:
            self.calefaccion_activa = True
            self.aire_acondicionado_activo = False
            intensidad = "MÁXIMA" if diferencia > 3 else "MODERADA"
            accion = f"🔥 CALEFACCIÓN {intensidad}: Calentando... (Δ = {diferencia:.1f}°C)"
        
        # ===== REGLA 3: HACE MUCHO CALOR → ENFRIAR =====
        elif diferencia < -self.umbral_tolerancia:
            self.calefaccion_activa = False
            self.aire_acondicionado_activo = True
            intensidad = "MÁXIMA" if abs(diferencia) > 3 else "MODERADA"
            accion = f"❄️ AIRE ACONDICIONADO {intensidad}: Enfriando... (Δ = {diferencia:.1f}°C)"
        
        # ===== REGLA 4: TEMPERATURA ÓPTIMA → STANDBY =====
        else:
            self.calefaccion_activa = False
            self.aire_acondicionado_activo = False
            accion = f"✅ STANDBY: Temperatura en rango objetivo ({temp_actual}°C ≈ {temp_deseada}°C)"
        
        # Contar cambios de estado (ciclos on/off)
        if (estado_anterior_calefaccion != self.calefaccion_activa or 
            estado_anterior_ac != self.aire_acondicionado_activo):
            self.ciclos_on_off += 1
        
        return accion
    
    def simular_dinamica_termica(self):
        """
        Simula el comportamiento físico de la temperatura ambiental.
        Modela: calentamiento/enfriamiento por HVAC + pérdidas naturales
        """
        # Efecto de calefacción
        if self.calefaccion_activa:
            self.temp_actual += self.tasa_calentamiento
            self.consumo_energetico += 0.05  # 50W por ciclo
        
        # Efecto de aire acondicionado
        if self.aire_acondicionado_activo:
            self.temp_actual -= self.tasa_enfriamiento
            self.consumo_energetico += 0.08  # 80W por ciclo
        
        # Pérdida/ganancia térmica natural (conducción, convección)
        fluctuacion = random.uniform(-self.perdida_termica_natural, 
                                     self.perdida_termica_natural)
        self.temp_actual += fluctuacion
        
        # Limitar temperatura a rangos realistas
        self.temp_actual = max(5, min(40, self.temp_actual))
    
    def actualizar_metricas(self):
        """
        Actualiza métricas de rendimiento del agente.
        """
        self.tiempo_total += 1
        
        # Verificar si está en rango objetivo
        if abs(self.temp_actual - self.temp_deseada) <= self.umbral_tolerancia:
            self.tiempo_en_rango += 1
        
        # Registrar historial para gráficos
        self.historial_temperatura.append(self.temp_actual)
        self.historial_tiempo.append(self.tiempo_total)
        
        # Limitar historial a últimas 100 muestras
        if len(self.historial_temperatura) > 100:
            self.historial_temperatura.pop(0)
            self.historial_tiempo.pop(0)
    
    def obtener_estadisticas(self):
        """
        Calcula y retorna estadísticas de rendimiento.
        
        Returns:
            dict: Diccionario con métricas de desempeño
        """
        porcentaje_en_rango = (self.tiempo_en_rango / max(self.tiempo_total, 1)) * 100
        
        return {
            'porcentaje_rango': porcentaje_en_rango,
            'ciclos_onoff': self.ciclos_on_off,
            'consumo_kwh': self.consumo_energetico,
            'tiempo_total': self.tiempo_total
        }


# ========================================================================
# CLASE: INTERFAZ GRÁFICA (GUI)
# ========================================================================

class InterfazTermostato:
    """
    Interfaz gráfica de usuario para el agente termostato.
    Usa Tkinter para crear aplicación de escritorio multiplataforma.
    """
    
    def __init__(self, root):
        """
        Inicializa la interfaz gráfica.
        
        Args:
            root: Ventana principal de Tkinter
        """
        self.root = root
        self.root.title("🌡️ Agente Termostato Inteligente v1.0")
        self.root.geometry("900x700")
        self.root.configure(bg='#ecf0f1')
        
        # Crear agente
        self.agente = AgenteTermostato(temp_inicial=18.0, temp_deseada=22.0)
        self.simulacion_activa = False
        
        # Crear interfaz
        self.crear_widgets()
        
    def crear_widgets(self):
        """
        Crea todos los elementos visuales de la interfaz.
        """
        # ===== TÍTULO PRINCIPAL =====
        titulo = tk.Label(
            self.root,
            text="🌡️ AGENTE TERMOSTATO INTELIGENTE",
            font=("Arial", 20, "bold"),
            bg='#2c3e50',
            fg='white',
            pady=15
        )
        titulo.pack(fill=tk.X)
        
        # ===== FRAME PRINCIPAL =====
        frame_principal = tk.Frame(self.root, bg='#ecf0f1')
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ===== PANEL IZQUIERDO: CONTROLES =====
        frame_controles = tk.LabelFrame(
            frame_principal,
            text="⚙️ Panel de Control",
            font=("Arial", 12, "bold"),
            bg='white',
            padx=15,
            pady=15
        )
        frame_controles.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Temperatura actual (DISPLAY)
        tk.Label(frame_controles, text="Temperatura Actual:", 
                 font=("Arial", 11), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.label_temp_actual = tk.Label(
            frame_controles,
            text="18.0°C",
            font=("Arial", 24, "bold"),
            fg='#e74c3c',
            bg='white'
        )
        self.label_temp_actual.grid(row=0, column=1, pady=5)
        
        # Temperatura deseada (CONTROL)
        tk.Label(frame_controles, text="Temperatura Deseada:", 
                 font=("Arial", 11), bg='white').grid(row=1, column=0, sticky='w', pady=5)
        self.slider_temp_deseada = tk.Scale(
            frame_controles,
            from_=15,
            to=30,
            orient=tk.HORIZONTAL,
            length=200,
            resolution=0.5,
            font=("Arial", 10),
            command=self.cambiar_temp_deseada
        )
        self.slider_temp_deseada.set(22.0)
        self.slider_temp_deseada.grid(row=1, column=1, pady=5)
        
        # Modo presencia
        tk.Label(frame_controles, text="Modo Presencia:", 
                 font=("Arial", 11), bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.var_presencia = tk.BooleanVar(value=True)
        self.check_presencia = tk.Checkbutton(
            frame_controles,
            text="Personas detectadas",
            variable=self.var_presencia,
            font=("Arial", 10),
            bg='white',
            command=self.cambiar_presencia
        )
        self.check_presencia.grid(row=2, column=1, sticky='w', pady=5)
        
        # Separador
        ttk.Separator(frame_controles, orient='horizontal').grid(
            row=3, column=0, columnspan=2, sticky='ew', pady=15
        )
        
        # Estado de actuadores
        tk.Label(frame_controles, text="Estado del Sistema:", 
                 font=("Arial", 12, "bold"), bg='white').grid(
                     row=4, column=0, columnspan=2, sticky='w', pady=(10, 5)
                 )
        
        self.label_calefaccion = tk.Label(
            frame_controles,
            text="🔥 Calefacción: APAGADA",
            font=("Arial", 10),
            bg='white',
            fg='gray'
        )
        self.label_calefaccion.grid(row=5, column=0, columnspan=2, sticky='w', pady=3)
        
        self.label_aire = tk.Label(
            frame_controles,
            text="❄️  Aire Acondicionado: APAGADO",
            font=("Arial", 10),
            bg='white',
            fg='gray'
        )
        self.label_aire.grid(row=6, column=0, columnspan=2, sticky='w', pady=3)
        
        # Acción actual del agente
        tk.Label(frame_controles, text="Acción del Agente:", 
                 font=("Arial", 12, "bold"), bg='white').grid(
                     row=7, column=0, columnspan=2, sticky='w', pady=(15, 5)
                 )
        
        self.label_accion = tk.Label(
            frame_controles,
            text="⏸️  Sistema en espera...",
            font=("Arial", 9),
            bg='#f8f9fa',
            fg='#2c3e50',
            wraplength=300,
            justify='left',
            relief=tk.RIDGE,
            padx=10,
            pady=10
        )
        self.label_accion.grid(row=8, column=0, columnspan=2, sticky='ew', pady=5)
        
        # Botones de control
        frame_botones = tk.Frame(frame_controles, bg='white')
        frame_botones.grid(row=9, column=0, columnspan=2, pady=20)
        
        self.btn_iniciar = tk.Button(
            frame_botones,
            text="▶️  Iniciar Simulación",
            font=("Arial", 11, "bold"),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=10,
            command=self.iniciar_simulacion
        )
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        
        self.btn_detener = tk.Button(
            frame_botones,
            text="⏸️  Detener",
            font=("Arial", 11, "bold"),
            bg='#e74c3c',
            fg='white',
            padx=20,
            pady=10,
            command=self.detener_simulacion,
            state=tk.DISABLED
        )
        self.btn_detener.pack(side=tk.LEFT, padx=5)
        
        # ===== PANEL DERECHO: ESTADÍSTICAS Y GRÁFICO =====
        frame_derecho = tk.Frame(frame_principal, bg='#ecf0f1')
        frame_derecho.grid(row=0, column=1, sticky="nsew")
        
        # Panel de estadísticas
        frame_stats = tk.LabelFrame(
            frame_derecho,
            text="📊 Métricas de Rendimiento",
            font=("Arial", 12, "bold"),
            bg='white',
            padx=15,
            pady=15
        )
        frame_stats.pack(fill=tk.X, pady=(0, 10))
        
        self.label_stats = tk.Label(
            frame_stats,
            text=self.generar_texto_estadisticas(),
            font=("Arial", 10),
            bg='white',
            justify='left'
        )
        self.label_stats.pack()
        
        # Gráfico de temperatura
        frame_grafico = tk.LabelFrame(
            frame_derecho,
            text="📈 Historial de Temperatura",
            font=("Arial", 12, "bold"),
            bg='white',
            padx=10,
            pady=10
        )
        frame_grafico.pack(fill=tk.BOTH, expand=True)
        
        # Crear figura de matplotlib
        self.fig, self.ax = plt.subplots(figsize=(5, 3), dpi=80)
        self.ax.set_xlabel('Tiempo (ciclos)', fontsize=9)
        self.ax.set_ylabel('Temperatura (°C)', fontsize=9)
        self.ax.set_title('Evolución Temporal', fontsize=10, fontweight='bold')
        self.ax.grid(True, alpha=0.3)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame_grafico)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Configurar pesos de grid para responsividad
        frame_principal.grid_columnconfigure(0, weight=1)
        frame_principal.grid_columnconfigure(1, weight=2)
        frame_principal.grid_rowconfigure(0, weight=1)
    
    def cambiar_temp_deseada(self, valor):
        """Callback cuando usuario cambia temperatura deseada."""
        self.agente.temp_deseada = float(valor)
    
    def cambiar_presencia(self):
        """Callback cuando usuario cambia estado de presencia."""
        self.agente.presencia_detectada = self.var_presencia.get()
    
    def generar_texto_estadisticas(self):
        """Genera texto formateado con estadísticas actuales."""
        stats = self.agente.obtener_estadisticas()
        texto = f"""
Tiempo en rango objetivo: {stats['porcentaje_rango']:.1f}%
Ciclos ON/OFF: {stats['ciclos_onoff']}
Consumo energético: {stats['consumo_kwh']:.3f} kWh
Tiempo total: {stats['tiempo_total']} ciclos
        """
        return texto.strip()
    
    def actualizar_interfaz(self):
        """Actualiza todos los elementos visuales con estado actual."""
        # Actualizar temperatura actual
        temp_color = '#e74c3c' if self.agente.temp_actual < self.agente.temp_deseada else '#3498db'
        if abs(self.agente.temp_actual - self.agente.temp_deseada) <= 1.0:
            temp_color = '#27ae60'
        
        self.label_temp_actual.config(
            text=f"{self.agente.temp_actual:.1f}°C",
            fg=temp_color
        )
        
        # Actualizar estado de calefacción
        if self.agente.calefaccion_activa:
            self.label_calefaccion.config(
                text="🔥 Calefacción: ENCENDIDA",
                fg='#e74c3c',
                font=("Arial", 10, "bold")
            )
        else:
            self.label_calefaccion.config(
                text="🔥 Calefacción: APAGADA",
                fg='gray',
                font=("Arial", 10)
            )
        
        # Actualizar estado de aire acondicionado
        if self.agente.aire_acondicionado_activo:
            self.label_aire.config(
                text="❄️  Aire Acondicionado: ENCENDIDO",
                fg='#3498db',
                font=("Arial", 10, "bold")
            )
        else:
            self.label_aire.config(
                text="❄️  Aire Acondicionado: APAGADO",
                fg='gray',
                font=("Arial", 10)
            )
        
        # Actualizar estadísticas
        self.label_stats.config(text=self.generar_texto_estadisticas())
        
        # Actualizar gráfico
        self.actualizar_grafico()
    
    def actualizar_grafico(self):
        """Actualiza el gráfico de temperatura vs tiempo."""
        self.ax.clear()
        
        if len(self.agente.historial_temperatura) > 0:
            # Graficar temperatura actual
            self.ax.plot(
                self.agente.historial_tiempo,
                self.agente.historial_temperatura,
                'b-',
                linewidth=2,
                label='Temp. Actual'
            )
            
            # Línea de temperatura deseada
            self.ax.axhline(
                y=self.agente.temp_deseada,
                color='green',
                linestyle='--',
                linewidth=2,
                label='Temp. Deseada'
            )
            
            # Zona de tolerancia
            self.ax.axhspan(
                self.agente.temp_deseada - 1,
                self.agente.temp_deseada + 1,
                alpha=0.2,
                color='green',
                label='Rango Objetivo (±1°C)'
            )
        
        self.ax.set_xlabel('Tiempo (ciclos)', fontsize=9)
        self.ax.set_ylabel('Temperatura (°C)', fontsize=9)
        self.ax.set_title('Evolución Temporal de Temperatura', fontsize=10, fontweight='bold')
        self.ax.legend(fontsize=8, loc='best')
        self.ax.grid(True, alpha=0.3)
        
        self.canvas.draw()
    
    def ciclo_simulacion(self):
        """
        Ejecuta un ciclo completo del agente:
        1. Percibir
        2. Razonar y actuar
        3. Simular física
        4. Actualizar métricas
        5. Actualizar interfaz
        """
        if not self.simulacion_activa:
            return
        
        # 1. Percibir entorno
        percepciones = self.agente.percibir()
        
        # 2. Razonar y ejecutar acción
        accion = self.agente.razonar_y_actuar(percepciones)
        self.label_accion.config(text=accion)
        
        # 3. Simular dinámica térmica
        self.agente.simular_dinamica_termica()
        
        # 4. Actualizar métricas
        self.agente.actualizar_metricas()
        
        # 5. Actualizar interfaz
        self.actualizar_interfaz()
        
        # Programar siguiente ciclo (cada 2 segundos = 2000 ms)
        self.root.after(2000, self.ciclo_simulacion)
    
    def iniciar_simulacion(self):
        """Inicia la simulación del agente."""
        self.simulacion_activa = True
        self.btn_iniciar.config(state=tk.DISABLED)
        self.btn_detener.config(state=tk.NORMAL)
        self.ciclo_simulacion()
    
    def detener_simulacion(self):
        """Detiene la simulación del agente."""
        self.simulacion_activa = False
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_detener.config(state=tk.DISABLED)
        self.label_accion.config(text="⏸️  Simulación detenida por el usuario")


# ========================================================================
# PUNTO DE ENTRADA PRINCIPAL
# ========================================================================

def main():
    """
    Función principal que inicia la aplicación.
    """
    print("="*70)
    print(" AGENTE TERMOSTATO INTELIGENTE")
    print(" Politécnico Colombiano Jaime Isaza Cadavid")
    print("="*70)
    print("\n✓ Iniciando interfaz gráfica...")
    
    # Crear ventana principal
    root = tk.Tk()
    
    # Crear interfaz
    app = InterfazTermostato(root)
    
    print("✓ Aplicación lista. Usa los controles para interactuar.\n")
    print("INSTRUCCIONES:")
    print("  1. Ajusta la 'Temperatura Deseada' con el slider")
    print("  2. Activa/desactiva 'Modo Presencia' según necesites")
    print("  3. Haz clic en 'Iniciar Simulación'")
    print("  4. Observa cómo el agente controla la temperatura automáticamente")
    print("  5. Revisa las métricas de rendimiento en tiempo real")
    print("\n" + "="*70 + "\n")
    
    # Iniciar loop de eventos de Tkinter
    root.mainloop()


if __name__ == "__main__":
    main()