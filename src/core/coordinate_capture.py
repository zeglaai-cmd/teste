"""
Capturador de Coordenadas Real do Mouse
Arquivo: src/core/coordinate_capture.py
"""

import time
import threading
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtGui import QCursor
import platform

try:
    # Windows
    if platform.system() == "Windows":
        import ctypes
        import ctypes.wintypes
        from ctypes import wintypes, windll
        
        # Definir estruturas do Windows
        class POINT(ctypes.Structure):
            _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
        
        class MSG(ctypes.Structure):
            _fields_ = [
                ("hwnd", wintypes.HWND),
                ("message", wintypes.UINT),
                ("wParam", wintypes.WPARAM),
                ("lParam", wintypes.LPARAM),
                ("time", wintypes.DWORD),
                ("pt", POINT)
            ]
        
        WINDOWS_AVAILABLE = True
    else:
        WINDOWS_AVAILABLE = False
        
except ImportError:
    WINDOWS_AVAILABLE = False

class CoordinateCapture(QObject):
    """Capturador de coordenadas real do mouse"""
    
    # Sinais
    coordinates_captured = Signal(int, int)  # x, y
    capture_cancelled = Signal()
    
    def __init__(self):
        super().__init__()
        self.capturing = False
        self.app_window = None
        
    def start_capture(self, app_window=None):
        """Iniciar captura de coordenadas"""
        
        if self.capturing:
            return
        
        self.app_window = app_window
        self.capturing = True
        
        # Minimizar a aplicação se fornecida
        if self.app_window:
            self.app_window.showMinimized()
        
        # Método baseado no sistema operacional
        if WINDOWS_AVAILABLE and platform.system() == "Windows":
            self._capture_windows()
        else:
            self._capture_fallback()
    
    def _capture_windows(self):
        """Captura usando API do Windows (mais precisa)"""
        
        def capture_thread():
            try:
                # Aguardar um momento para o usuário se posicionar
                time.sleep(0.5)
                
                # Hook do mouse
                WH_MOUSE_LL = 14
                WM_LBUTTONDOWN = 0x0201
                
                def low_level_mouse_proc(nCode, wParam, lParam):
                    if nCode >= 0 and wParam == WM_LBUTTONDOWN and self.capturing:
                        # Obter posição do cursor
                        point = POINT()
                        windll.user32.GetCursorPos(ctypes.byref(point))
                        
                        # Emitir coordenadas capturadas
                        self.coordinates_captured.emit(point.x, point.y)
                        
                        # Parar captura
                        self.capturing = False
                        
                        # Restaurar janela da aplicação
                        if self.app_window:
                            QTimer.singleShot(100, self._restore_app_window)
                        
                        # Remover hook
                        windll.user32.UnhookWindowsHookEx(hook)
                        return 1  # Consumir o evento
                    
                    return windll.user32.CallNextHookEx(hook, nCode, wParam, lParam)
                
                # Definir tipo da função
                HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
                hook_proc = HOOKPROC(low_level_mouse_proc)
                
                # Instalar hook
                hook = windll.user32.SetWindowsHookExW(
                    WH_MOUSE_LL,
                    hook_proc,
                    windll.kernel32.GetModuleHandleW(None),
                    0
                )
                
                if not hook:
                    raise Exception("Falha ao instalar hook do mouse")
                
                # Loop de mensagens
                msg = MSG()
                while self.capturing:
                    bRet = windll.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                    if bRet == 0:  # WM_QUIT
                        break
                    elif bRet == -1:  # Error
                        break
                    else:
                        windll.user32.TranslateMessage(ctypes.byref(msg))
                        windll.user32.DispatchMessageW(ctypes.byref(msg))
                
                # Limpar hook
                if hook:
                    windll.user32.UnhookWindowsHookEx(hook)
                    
            except Exception as e:
                print(f"Erro na captura Windows: {e}")
                self._capture_fallback_thread()
        
        # Executar em thread separada
        thread = threading.Thread(target=capture_thread, daemon=True)
        thread.start()
    
    def _capture_fallback(self):
        """Captura usando método de fallback (polling)"""
        
        def capture_thread():
            self._capture_fallback_thread()
        
        thread = threading.Thread(target=capture_thread, daemon=True)
        thread.start()
    
    def _capture_fallback_thread(self):
        """Thread de captura fallback"""
        
        try:
            # Aguardar posicionamento
            time.sleep(1.0)
            
            # Estado anterior do mouse
            prev_buttons = QApplication.mouseButtons()
            
            # Loop de verificação
            while self.capturing:
                current_buttons = QApplication.mouseButtons()
                
                # Verificar se botão esquerdo foi pressionado
                if (current_buttons != prev_buttons and 
                    current_buttons & 1):  # Botão esquerdo
                    
                    # Capturar posição
                    pos = QCursor.pos()
                    self.coordinates_captured.emit(pos.x(), pos.y())
                    
                    # Parar captura
                    self.capturing = False
                    
                    # Restaurar janela
                    if self.app_window:
                        QTimer.singleShot(100, self._restore_app_window)
                    
                    break
                
                prev_buttons = current_buttons
                time.sleep(0.05)  # 50ms polling
                
        except Exception as e:
            print(f"Erro na captura fallback: {e}")
            self.capture_cancelled.emit()
            self.capturing = False
    
    def _restore_app_window(self):
        """Restaurar janela da aplicação"""
        
        if self.app_window:
            self.app_window.showNormal()
            self.app_window.raise_()
            self.app_window.activateWindow()
    
    def cancel_capture(self):
        """Cancelar captura"""
        
        self.capturing = False
        
        if self.app_window:
            self._restore_app_window()
        
        self.capture_cancelled.emit()

# Instância global
coordinate_capture = CoordinateCapture()