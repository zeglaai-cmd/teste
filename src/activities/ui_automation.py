"""
UI Automation - Automação avançada de interface com pywinauto
Arquivo: src/activities/ui_automation.py
"""

import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

try:
    import pywinauto
    from pywinauto import Application, findwindows
    from pywinauto.controls.uiawrapper import UIAWrapper
    PYWINAUTO_AVAILABLE = True
except ImportError:
    PYWINAUTO_AVAILABLE = False
    print("⚠️ pywinauto não instalado. Execute: pip install pywinauto")

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
    # Configurações de segurança do pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.1
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    print("⚠️ pyautogui não instalado. Execute: pip install pyautogui")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️ Pillow não instalado. Execute: pip install Pillow")

class UIElementSelector:
    """Classe para seletores de elementos UI"""
    
    def __init__(self):
        self.logger = logging.getLogger("ui_selector")
    
    def parse_selector(self, selector: str) -> Dict[str, Any]:
        """Parse de seletor no formato 'app:Calculator|class:Button|text:1'"""
        
        selector_dict = {}
        
        # Formatos suportados:
        # "app:Calculator|class:Button|text:1"
        # "title:Notepad|class:Edit"
        # "process:notepad.exe|title:*Notepad*"
        # "coordinates:100,200"
        
        if 'coordinates:' in selector:
            # Coordenadas diretas
            coords = selector.replace('coordinates:', '').strip()
            try:
                x, y = map(int, coords.split(','))
                selector_dict['coordinates'] = (x, y)
            except:
                raise ValueError(f"Coordenadas inválidas: {coords}")
        
        else:
            # Parse de atributos separados por |
            parts = selector.split('|')
            
            for part in parts:
                if ':' not in part:
                    continue
                
                key, value = part.split(':', 1)
                key = key.strip().lower()
                value = value.strip()
                
                # Mapear chaves para propriedades do pywinauto
                if key == 'app':
                    selector_dict['app_name'] = value
                elif key == 'process':
                    selector_dict['process'] = value
                elif key == 'title':
                    selector_dict['title'] = value
                elif key == 'class':
                    selector_dict['class_name'] = value
                elif key == 'text':
                    selector_dict['title'] = value  # text é mapeado para title
                elif key == 'control_id':
                    selector_dict['control_id'] = int(value)
                elif key == 'automation_id':
                    selector_dict['automation_id'] = value
                else:
                    selector_dict[key] = value
        
        return selector_dict
    
    def find_window(self, selector: Dict[str, Any]) -> Optional['Application']:
        """Encontrar janela da aplicação"""
        
        if not PYWINAUTO_AVAILABLE:
            raise RuntimeError("pywinauto não está disponível")
        
        try:
            app = None
            
            # Tentar conectar por processo
            if 'process' in selector:
                process_name = selector['process']
                if not process_name.endswith('.exe'):
                    process_name += '.exe'
                
                app = Application().connect(process=process_name)
                self.logger.debug(f"Conectado ao processo: {process_name}")
            
            # Tentar conectar por título da janela
            elif 'title' in selector:
                title = selector['title']
                app = Application().connect(title_re=title.replace('*', '.*'))
                self.logger.debug(f"Conectado por título: {title}")
            
            # Tentar conectar por nome da aplicação
            elif 'app_name' in selector:
                app_name = selector['app_name']
                
                # Procurar janelas por título que contenha o nome da app
                windows = findwindows.find_windows(title_re=f".*{app_name}.*")
                if windows:
                    app = Application().connect(handle=windows[0])
                    self.logger.debug(f"Conectado à app: {app_name}")
            
            return app
        
        except Exception as e:
            self.logger.warning(f"Erro ao encontrar janela: {e}")
            return None
    
    def find_element(self, app: 'Application', selector: Dict[str, Any]) -> Optional['UIAWrapper']:
        """Encontrar elemento dentro da aplicação"""
        
        try:
            # Obter janela principal
            window = app.top_window()
            
            # Construir critérios de busca
            criteria = {}
            
            if 'class_name' in selector:
                criteria['class_name'] = selector['class_name']
            
            if 'title' in selector:
                criteria['title'] = selector['title']
            
            if 'control_id' in selector:
                criteria['control_id'] = selector['control_id']
            
            if 'automation_id' in selector:
                criteria['auto_id'] = selector['automation_id']
            
            # Buscar elemento
            if criteria:
                element = window.child_window(**criteria)
                return element
            else:
                return window
        
        except Exception as e:
            self.logger.warning(f"Erro ao encontrar elemento: {e}")
            return None

class UIAutomationActivities:
    """Atividades de automação de UI"""
    
    def __init__(self):
        self.logger = logging.getLogger("ui_automation")
        self.selector = UIElementSelector()

def execute_ui_click_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para clicar em elemento da UI
    
    Parâmetros:
    - selector: Seletor do elemento
    - click_type: Tipo de clique (left, right, double)
    - wait_timeout: Timeout para encontrar elemento
    - screenshot: Capturar screenshot antes/depois
    """
    
    selector_str = parameters.get('selector', '')
    click_type = parameters.get('click_type', 'left')
    wait_timeout = parameters.get('wait_timeout', 10)
    take_screenshot = parameters.get('screenshot', False)
    
    if not selector_str:
        raise ValueError("Seletor do elemento é obrigatório")
    
    context.log(f"Clicando em elemento: {selector_str}")
    
    # Screenshot inicial se solicitado
    if take_screenshot:
        _take_screenshot(context, "before_click")
    
    try:
        # Parse do seletor
        ui_selector = UIElementSelector()
        selector_dict = ui_selector.parse_selector(selector_str)
        
        # Clique por coordenadas diretas
        if 'coordinates' in selector_dict:
            x, y = selector_dict['coordinates']
            context.log(f"Clicando nas coordenadas: ({x}, {y})")
            
            if PYAUTOGUI_AVAILABLE:
                if click_type == 'right':
                    pyautogui.rightClick(x, y)
                elif click_type == 'double':
                    pyautogui.doubleClick(x, y)
                else:
                    pyautogui.click(x, y)
            else:
                raise RuntimeError("pyautogui não disponível para clique por coordenadas")
        
        # Clique usando pywinauto
        elif PYWINAUTO_AVAILABLE:
            # Encontrar aplicação
            app = ui_selector.find_window(selector_dict)
            if not app:
                raise Exception("Não foi possível encontrar a aplicação/janela")
            
            # Encontrar elemento
            element = ui_selector.find_element(app, selector_dict)
            if not element:
                raise Exception("Não foi possível encontrar o elemento")
            
            # Aguardar elemento ficar disponível
            element.wait('ready', timeout=wait_timeout)
            
            # Executar clique
            if click_type == 'right':
                element.right_click()
            elif click_type == 'double':
                element.double_click()
            else:
                element.click()
            
            context.log("Clique executado com sucesso via pywinauto")
        
        else:
            raise RuntimeError("Nenhuma biblioteca de automação UI disponível")
        
        # Screenshot final se solicitado
        if take_screenshot:
            _take_screenshot(context, "after_click")
        
        return {
            'selector': selector_str,
            'click_type': click_type,
            'method': 'coordinates' if 'coordinates' in selector_dict else 'pywinauto',
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro no clique UI: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ui_type_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para digitar texto
    
    Parâmetros:
    - text: Texto a digitar
    - selector: Seletor do elemento (opcional)
    - clear_first: Limpar campo antes de digitar
    - press_enter: Pressionar Enter após digitar
    """
    
    text = parameters.get('text', '')
    selector_str = parameters.get('selector', '')
    clear_first = parameters.get('clear_first', False)
    press_enter = parameters.get('press_enter', False)
    
    if not text:
        raise ValueError("Texto é obrigatório")
    
    # Resolver variáveis no texto
    if isinstance(text, str) and '${' in text:
        for var_name, var_value in context.variables.items():
            text = text.replace(f'${{{var_name}}}', str(var_value))
    
    context.log(f"Digitando texto: {text[:50]}{'...' if len(text) > 50 else ''}")
    
    try:
        # Se há seletor, focar no elemento primeiro
        if selector_str and PYWINAUTO_AVAILABLE:
            ui_selector = UIElementSelector()
            selector_dict = ui_selector.parse_selector(selector_str)
            
            # Encontrar e focar no elemento
            app = ui_selector.find_window(selector_dict)
            if app:
                element = ui_selector.find_element(app, selector_dict)
                if element:
                    element.set_focus()
                    
                    if clear_first:
                        element.type_keys('^a')  # Ctrl+A para selecionar tudo
                        time.sleep(0.1)
                    
                    # Digitar texto
                    element.type_keys(text)
                    
                    if press_enter:
                        element.type_keys('{ENTER}')
                    
                    context.log("Texto digitado via pywinauto")
                    return {
                        'text': text,
                        'method': 'pywinauto',
                        'status': 'success'
                    }
        
        # Fallback para pyautogui (digitação global)
        if PYAUTOGUI_AVAILABLE:
            if clear_first:
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.1)
            
            pyautogui.typewrite(text, interval=0.01)
            
            if press_enter:
                pyautogui.press('enter')
            
            context.log("Texto digitado via pyautogui")
            return {
                'text': text,
                'method': 'pyautogui',
                'status': 'success'
            }
        
        else:
            raise RuntimeError("Nenhuma biblioteca de automação disponível")
    
    except Exception as e:
        error_msg = f"Erro ao digitar: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ui_get_text_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para obter texto de elemento
    
    Parâmetros:
    - selector: Seletor do elemento
    - variable_name: Nome da variável para armazenar o texto
    """
    
    selector_str = parameters.get('selector', '')
    variable_name = parameters.get('variable_name', 'extracted_text')
    
    if not selector_str:
        raise ValueError("Seletor do elemento é obrigatório")
    
    context.log(f"Obtendo texto do elemento: {selector_str}")
    
    try:
        if not PYWINAUTO_AVAILABLE:
            raise RuntimeError("pywinauto não está disponível")
        
        # Parse do seletor
        ui_selector = UIElementSelector()
        selector_dict = ui_selector.parse_selector(selector_str)
        
        # Encontrar aplicação e elemento
        app = ui_selector.find_window(selector_dict)
        if not app:
            raise Exception("Não foi possível encontrar a aplicação/janela")
        
        element = ui_selector.find_element(app, selector_dict)
        if not element:
            raise Exception("Não foi possível encontrar o elemento")
        
        # Obter texto do elemento
        text = ""
        
        # Tentar diferentes propriedades para obter texto
        try:
            text = element.get_value()  # Para campos de entrada
        except:
            try:
                text = element.window_text()  # Para labels e botões
            except:
                try:
                    text = element.texts()[0] if element.texts() else ""  # Fallback
                except:
                    text = str(element)  # Último recurso
        
        # Armazenar em variável
        context.set_variable(variable_name, text)
        
        context.log(f"Texto obtido: {text[:100]}{'...' if len(text) > 100 else ''}")
        
        return {
            'selector': selector_str,
            'text': text,
            'variable_name': variable_name,
            'length': len(text),
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao obter texto: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ui_screenshot_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para capturar screenshot
    
    Parâmetros:
    - file_path: Caminho para salvar screenshot
    - region: Região para capturar (x,y,width,height) - opcional
    - element_selector: Seletor de elemento para capturar - opcional
    """
    
    file_path = parameters.get('file_path', '')
    region = parameters.get('region', '')
    element_selector = parameters.get('element_selector', '')
    
    context.log("Capturando screenshot")
    
    try:
        # Gerar nome de arquivo se não fornecido
        if not file_path:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            file_path = f"data/temp/screenshot_{timestamp}.png"
        
        # Resolver variáveis no caminho
        if isinstance(file_path, str) and '${' in file_path:
            for var_name, var_value in context.variables.items():
                file_path = file_path.replace(f'${{{var_name}}}', str(var_value))
        
        # Criar diretório se não existir
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        screenshot = None
        
        # Screenshot de elemento específico
        if element_selector and PYWINAUTO_AVAILABLE:
            try:
                ui_selector = UIElementSelector()
                selector_dict = ui_selector.parse_selector(element_selector)
                
                app = ui_selector.find_window(selector_dict)
                element = ui_selector.find_element(app, selector_dict)
                
                if element:
                    # Obter coordenadas do elemento
                    rect = element.rectangle()
                    region = (rect.left, rect.top, rect.width(), rect.height())
                    
                    if PYAUTOGUI_AVAILABLE:
                        screenshot = pyautogui.screenshot(region=region)
            except:
                pass  # Fallback para screenshot completo
        
        # Screenshot de região específica
        elif region and PYAUTOGUI_AVAILABLE:
            try:
                # Parse da região: "x,y,width,height"
                x, y, width, height = map(int, region.split(','))
                screenshot = pyautogui.screenshot(region=(x, y, width, height))
            except:
                pass  # Fallback para screenshot completo
        
        # Screenshot completo
        if screenshot is None and PYAUTOGUI_AVAILABLE:
            screenshot = pyautogui.screenshot()
        
        if screenshot and PIL_AVAILABLE:
            screenshot.save(file_path)
            context.log(f"Screenshot salvo: {file_path}")
            
            # Armazenar caminho em variável
            context.set_variable("screenshot_path", file_path)
            
            return {
                'file_path': file_path,
                'size': f"{screenshot.width}x{screenshot.height}",
                'status': 'success'
            }
        
        else:
            raise RuntimeError("Bibliotecas necessárias não disponíveis (pyautogui, Pillow)")
    
    except Exception as e:
        error_msg = f"Erro ao capturar screenshot: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ui_wait_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para aguardar elemento aparecer/desaparecer
    
    Parâmetros:
    - selector: Seletor do elemento
    - wait_for: 'appear' ou 'disappear'
    - timeout: Timeout em segundos
    - check_interval: Intervalo entre verificações
    """
    
    selector_str = parameters.get('selector', '')
    wait_for = parameters.get('wait_for', 'appear')
    timeout = parameters.get('timeout', 30)
    check_interval = parameters.get('check_interval', 1)
    
    if not selector_str:
        raise ValueError("Seletor do elemento é obrigatório")
    
    context.log(f"Aguardando elemento {wait_for}: {selector_str}")
    
    start_time = time.time()
    
    try:
        while time.time() - start_time < timeout:
            try:
                ui_selector = UIElementSelector()
                selector_dict = ui_selector.parse_selector(selector_str)
                
                # Tentar encontrar elemento
                element_found = False
                
                if PYWINAUTO_AVAILABLE:
                    app = ui_selector.find_window(selector_dict)
                    if app:
                        element = ui_selector.find_element(app, selector_dict)
                        if element and element.exists():
                            element_found = True
                
                # Verificar condição
                if wait_for == 'appear' and element_found:
                    elapsed = time.time() - start_time
                    context.log(f"Elemento encontrado após {elapsed:.2f}s")
                    return {
                        'selector': selector_str,
                        'wait_for': wait_for,
                        'elapsed_time': elapsed,
                        'status': 'success'
                    }
                
                elif wait_for == 'disappear' and not element_found:
                    elapsed = time.time() - start_time
                    context.log(f"Elemento desapareceu após {elapsed:.2f}s")
                    return {
                        'selector': selector_str,
                        'wait_for': wait_for,
                        'elapsed_time': elapsed,
                        'status': 'success'
                    }
            
            except Exception:
                # Continuar tentando
                pass
            
            # Aguardar antes da próxima verificação
            time.sleep(check_interval)
        
        # Timeout atingido
        raise Exception(f"Timeout de {timeout}s atingido aguardando elemento {wait_for}")
    
    except Exception as e:
        error_msg = f"Erro ao aguardar elemento: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ui_send_keys_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para enviar teclas especiais
    
    Parâmetros:
    - keys: Teclas a enviar (ex: '{ENTER}', '{TAB}', '^c', etc.)
    - selector: Seletor do elemento (opcional)
    """
    
    keys = parameters.get('keys', '')
    selector_str = parameters.get('selector', '')
    
    if not keys:
        raise ValueError("Teclas são obrigatórias")
    
    context.log(f"Enviando teclas: {keys}")
    
    try:
        # Se há seletor, focar no elemento primeiro
        if selector_str and PYWINAUTO_AVAILABLE:
            ui_selector = UIElementSelector()
            selector_dict = ui_selector.parse_selector(selector_str)
            
            app = ui_selector.find_window(selector_dict)
            if app:
                element = ui_selector.find_element(app, selector_dict)
                if element:
                    element.set_focus()
                    element.type_keys(keys)
                    
                    context.log("Teclas enviadas via pywinauto")
                    return {
                        'keys': keys,
                        'method': 'pywinauto',
                        'status': 'success'
                    }
        
        # Fallback para pyautogui
        if PYAUTOGUI_AVAILABLE:
            # Mapear teclas especiais
            key_mapping = {
                '{ENTER}': 'enter',
                '{TAB}': 'tab',
                '{ESC}': 'escape',
                '{SPACE}': 'space',
                '{BACKSPACE}': 'backspace',
                '{DELETE}': 'delete',
                '{UP}': 'up',
                '{DOWN}': 'down',
                '{LEFT}': 'left',
                '{RIGHT}': 'right',
                '{HOME}': 'home',
                '{END}': 'end',
                '{PAGEUP}': 'pageup',
                '{PAGEDOWN}': 'pagedown',
                '{F1}': 'f1', '{F2}': 'f2', '{F3}': 'f3', '{F4}': 'f4',
                '{F5}': 'f5', '{F6}': 'f6', '{F7}': 'f7', '{F8}': 'f8',
                '{F9}': 'f9', '{F10}': 'f10', '{F11}': 'f11', '{F12}': 'f12'
            }
            
            # Processar teclas
            if keys in key_mapping:
                pyautogui.press(key_mapping[keys])
            elif keys.startswith('^'):  # Ctrl+tecla
                key = keys[1:].lower()
                pyautogui.hotkey('ctrl', key)
            elif keys.startswith('+'):  # Shift+tecla
                key = keys[1:].lower()
                pyautogui.hotkey('shift', key)
            elif keys.startswith('%'):  # Alt+tecla
                key = keys[1:].lower()
                pyautogui.hotkey('alt', key)
            else:
                # Teclas literais
                for char in keys:
                    pyautogui.press(char)
            
            context.log("Teclas enviadas via pyautogui")
            return {
                'keys': keys,
                'method': 'pyautogui',
                'status': 'success'
            }
        
        else:
            raise RuntimeError("Nenhuma biblioteca de automação disponível")
    
    except Exception as e:
        error_msg = f"Erro ao enviar teclas: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def _take_screenshot(context, prefix: str):
    """Função auxiliar para capturar screenshot"""
    try:
        if PYAUTOGUI_AVAILABLE and PIL_AVAILABLE:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            file_path = f"data/temp/{prefix}_{timestamp}.png"
            
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            screenshot = pyautogui.screenshot()
            screenshot.save(file_path)
            
            context.log(f"Screenshot capturado: {file_path}")
            context.set_variable(f"{prefix}_screenshot", file_path)
    except:
        pass  # Ignorar erros de screenshot auxiliar

# Função para verificar disponibilidade das bibliotecas
def check_ui_automation_requirements() -> Dict[str, bool]:
    """Verificar se as bibliotecas necessárias estão disponíveis"""
    return {
        'pywinauto': PYWINAUTO_AVAILABLE,
        'pyautogui': PYAUTOGUI_AVAILABLE,
        'pillow': PIL_AVAILABLE
    }