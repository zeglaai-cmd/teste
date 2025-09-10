"""
Web Automation - Automação web completa com Selenium (THREAD-SAFE)

Arquivo: src/activities/web_automation.py
"""

import time
import logging
import threading
from typing import Dict, List, Any, Optional
from pathlib import Path
import json

# Verificações de importação seguras
SELENIUM_AVAILABLE = False
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.webdriver.support.ui import WebDriverWait, Select
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.firefox.service import Service as FirefoxService
    from selenium.webdriver.edge.service import Service as EdgeService
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    print("⚠️ selenium não instalado. Execute: pip install selenium")

REQUESTS_AVAILABLE = False
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    print("⚠️ requests não instalado. Execute: pip install requests")

class ThreadSafeWebDriverManager:
    """Gerenciador Thread-Safe de WebDrivers do Selenium"""

    def __init__(self):
        self.logger = logging.getLogger("webdriver_manager")
        self.active_drivers: Dict[str, webdriver.Remote] = {}
        self._lock = threading.RLock()  # Thread safety
        
        # Configurações padrão
        self.default_timeout = 30
        self.default_implicit_wait = 10

    def create_driver(self, browser: str = "chrome", headless: bool = False,
                     window_size: str = "1920,1080", **options) -> webdriver.Remote:
        """Criar novo WebDriver de forma thread-safe"""
        if not SELENIUM_AVAILABLE:
            raise RuntimeError("Selenium não está disponível")

        with self._lock:
            driver_options = None
            driver = None

            try:
                if browser.lower() == "chrome":
                    from selenium.webdriver.chrome.options import Options
                    driver_options = Options()
                    
                    if headless:
                        driver_options.add_argument("--headless")
                    
                    driver_options.add_argument(f"--window-size={window_size}")
                    driver_options.add_argument("--no-sandbox")
                    driver_options.add_argument("--disable-dev-shm-usage")
                    driver_options.add_argument("--disable-gpu")
                    driver_options.add_argument("--disable-blink-features=AutomationControlled")
                    
                    # Opções personalizadas
                    for key, value in options.items():
                        if key.startswith("chrome_"):
                            driver_options.add_argument(f"--{key[7:]}={value}")

                    driver = webdriver.Chrome(options=driver_options)

                elif browser.lower() == "firefox":
                    from selenium.webdriver.firefox.options import Options
                    driver_options = Options()
                    
                    if headless:
                        driver_options.add_argument("--headless")

                    driver = webdriver.Firefox(options=driver_options)

                elif browser.lower() == "edge":
                    from selenium.webdriver.edge.options import Options
                    driver_options = Options()
                    
                    if headless:
                        driver_options.add_argument("--headless")

                    driver = webdriver.Edge(options=driver_options)

                else:
                    raise ValueError(f"Browser não suportado: {browser}")

                # Configurar timeouts
                driver.implicitly_wait(self.default_implicit_wait)
                driver.set_page_load_timeout(self.default_timeout)

                self.logger.info(f"WebDriver {browser} criado com sucesso")
                return driver

            except Exception as e:
                self.logger.error(f"Erro ao criar WebDriver {browser}: {e}")
                if driver:
                    try:
                        driver.quit()
                    except:
                        pass
                raise

    def get_or_create_driver(self, session_name: str = "default",
                           browser: str = "chrome", **options) -> webdriver.Remote:
        """Obter driver existente ou criar novo (thread-safe)"""
        with self._lock:
            if session_name in self.active_drivers:
                driver = self.active_drivers[session_name]
                
                # Verificar se driver ainda está ativo
                try:
                    driver.current_url  # Teste simples
                    return driver
                except Exception:
                    # Driver morreu, remover da lista
                    try:
                        driver.quit()
                    except:
                        pass
                    del self.active_drivers[session_name]
                    self.logger.warning(f"Driver {session_name} estava inativo, criando novo")

            # Criar novo driver
            driver = self.create_driver(browser, **options)
            self.active_drivers[session_name] = driver
            self.logger.info(f"Driver {session_name} criado e registrado")
            return driver

    def close_driver(self, session_name: str = "default"):
        """Fechar driver específico (thread-safe)"""
        with self._lock:
            if session_name in self.active_drivers:
                try:
                    self.active_drivers[session_name].quit()
                    self.logger.info(f"Driver {session_name} fechado com sucesso")
                except Exception as e:
                    self.logger.warning(f"Erro ao fechar driver {session_name}: {e}")
                finally:
                    del self.active_drivers[session_name]

    def close_all_drivers(self):
        """Fechar todos os drivers (thread-safe)"""
        with self._lock:
            for session_name in list(self.active_drivers.keys()):
                self.close_driver(session_name)
            self.logger.info("Todos os drivers foram fechados")

    def get_active_sessions(self) -> List[str]:
        """Obter lista de sessões ativas"""
        with self._lock:
            return list(self.active_drivers.keys())

# Instância global thread-safe
_web_driver_manager = None
_manager_lock = threading.Lock()

def get_web_driver_manager() -> ThreadSafeWebDriverManager:
    """Obter instância thread-safe do gerenciador de drivers"""
    global _web_driver_manager
    
    if _web_driver_manager is None:
        with _manager_lock:
            if _web_driver_manager is None:  # Double-check locking
                _web_driver_manager = ThreadSafeWebDriverManager()
    
    return _web_driver_manager

class WebElementSelector:
    """Seletor de elementos web otimizado"""

    @staticmethod
    def parse_selector(selector: str) -> tuple:
        """Parse de seletor web com validação"""
        if not selector or not isinstance(selector, str):
            raise ValueError("Seletor deve ser uma string não vazia")
        
        # Formatos suportados com validação
        selector = selector.strip()
        
        if selector.startswith('id:'):
            return By.ID, selector[3:]
        elif selector.startswith('name:'):
            return By.NAME, selector[5:]
        elif selector.startswith('class:'):
            return By.CLASS_NAME, selector[6:]
        elif selector.startswith('tag:'):
            return By.TAG_NAME, selector[4:]
        elif selector.startswith('xpath:'):
            return By.XPATH, selector[6:]
        elif selector.startswith('css:'):
            return By.CSS_SELECTOR, selector[4:]
        elif selector.startswith('text:'):
            return By.LINK_TEXT, selector[5:]
        elif selector.startswith('partial_text:'):
            return By.PARTIAL_LINK_TEXT, selector[13:]
        else:
            # Default para CSS selector
            return By.CSS_SELECTOR, selector

def execute_web_navigate_activity(context, parameters: Dict[str, Any]):
    """Atividade para navegar para URL (THREAD-SAFE)"""
    url = parameters.get('url', '')
    session_name = parameters.get('session_name', 'default')
    browser = parameters.get('browser', 'chrome')
    headless = parameters.get('headless', False)
    wait_for_load = parameters.get('wait_for_load', True)
    timeout = parameters.get('timeout', 30)

    if not url:
        raise ValueError("URL é obrigatória")

    # Resolver variáveis na URL
    url = context.resolve_variable_references(url)

    context.log(f"🌐 Navegando para: {url}")

    try:
        if not SELENIUM_AVAILABLE:
            raise RuntimeError("Selenium não está disponível")

        # Obter ou criar driver de forma thread-safe
        driver_manager = get_web_driver_manager()
        driver = driver_manager.get_or_create_driver(
            session_name=session_name,
            browser=browser,
            headless=headless,
            timeout=timeout
        )

        # Navegar para URL com timeout
        driver.set_page_load_timeout(timeout)
        driver.get(url)

        # Aguardar carregamento se solicitado
        if wait_for_load:
            WebDriverWait(driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

        # Obter informações da página
        current_url = driver.current_url
        page_title = driver.title

        # Armazenar informações no contexto
        context.set_variable("current_url", current_url)
        context.set_variable("page_title", page_title)

        context.log(f"✅ Navegação concluída. Título: {page_title}")

        return {
            'url': url,
            'current_url': current_url,
            'page_title': page_title,
            'session_name': session_name,
            'browser': browser,
            'headless': headless,
            'status': 'success'
        }

    except TimeoutException:
        error_msg = f"Timeout ao navegar para {url} ({timeout}s)"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro na navegação: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_web_click_activity(context, parameters: Dict[str, Any]):
    """Atividade para clicar em elemento web"""
    selector = parameters.get('selector', '')
    session_name = parameters.get('session_name', 'default')
    wait_timeout = parameters.get('wait_timeout', 10)
    click_type = parameters.get('click_type', 'click')
    scroll_to_element = parameters.get('scroll_to_element', True)

    if not selector:
        raise ValueError("Seletor do elemento é obrigatório")

    context.log(f"🖱️ Clicando em elemento: {selector}")

    try:
        if not SELENIUM_AVAILABLE:
            raise RuntimeError("Selenium não está disponível")

        # Obter driver
        driver_manager = get_web_driver_manager()
        
        with driver_manager._lock:
            if session_name not in driver_manager.active_drivers:
                raise Exception(f"Sessão de browser '{session_name}' não encontrada")
            
            driver = driver_manager.active_drivers[session_name]

        # Parse do seletor
        by, value = WebElementSelector.parse_selector(selector)

        # Aguardar elemento aparecer e ser clicável
        wait = WebDriverWait(driver, wait_timeout)
        element = wait.until(EC.element_to_be_clickable((by, value)))

        # Rolar até o elemento se solicitado
        if scroll_to_element:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            time.sleep(0.5)  # Pequena pausa após scroll

        # Executar clique baseado no tipo
        if click_type == 'right_click':
            ActionChains(driver).context_click(element).perform()
        elif click_type == 'double_click':
            ActionChains(driver).double_click(element).perform()
        elif click_type == 'click_and_hold':
            ActionChains(driver).click_and_hold(element).perform()
        else:  # click padrão
            element.click()

        context.log("✅ Clique executado com sucesso")

        return {
            'selector': selector,
            'click_type': click_type,
            'element_tag': element.tag_name,
            'element_text': element.text[:100] if element.text else '',
            'session_name': session_name,
            'status': 'success'
        }

    except TimeoutException:
        error_msg = f"Timeout ao aguardar elemento clicável: {selector} ({wait_timeout}s)"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro ao clicar: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_web_type_activity(context, parameters: Dict[str, Any]):
    """Atividade para digitar em elemento web"""
    selector = parameters.get('selector', '')
    text = parameters.get('text', '')
    session_name = parameters.get('session_name', 'default')
    clear_first = parameters.get('clear_first', True)
    press_enter = parameters.get('press_enter', False)
    wait_timeout = parameters.get('wait_timeout', 10)

    if not selector:
        raise ValueError("Seletor do elemento é obrigatório")

    # Resolver variáveis no texto
    text = context.resolve_variable_references(text)

    context.log(f"⌨️ Digitando em elemento: {selector}")

    try:
        if not SELENIUM_AVAILABLE:
            raise RuntimeError("Selenium não está disponível")

        # Obter driver
        driver_manager = get_web_driver_manager()
        
        with driver_manager._lock:
            if session_name not in driver_manager.active_drivers:
                raise Exception(f"Sessão de browser '{session_name}' não encontrada")
            
            driver = driver_manager.active_drivers[session_name]

        # Parse do seletor e encontrar elemento
        by, value = WebElementSelector.parse_selector(selector)
        
        wait = WebDriverWait(driver, wait_timeout)
        element = wait.until(EC.presence_of_element_located((by, value)))

        # Rolar até o elemento
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.2)

        # Focar no elemento
        element.click()

        # Limpar campo se solicitado
        if clear_first:
            element.clear()
            # Fallback para seleção total + delete
            element.send_keys(Keys.CONTROL + "a")
            time.sleep(0.1)

        # Digitar texto
        if text:
            element.send_keys(text)

        # Pressionar Enter se solicitado
        if press_enter:
            element.send_keys(Keys.RETURN)

        context.log(f"✅ Texto digitado: {text[:50]}{'...' if len(text) > 50 else ''}")

        return {
            'selector': selector,
            'text': text,
            'text_length': len(text),
            'clear_first': clear_first,
            'press_enter': press_enter,
            'session_name': session_name,
            'status': 'success'
        }

    except TimeoutException:
        error_msg = f"Timeout ao aguardar elemento: {selector} ({wait_timeout}s)"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro ao digitar: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_web_get_text_activity(context, parameters: Dict[str, Any]):
    """Atividade para obter texto de elemento web"""
    selector = parameters.get('selector', '')
    session_name = parameters.get('session_name', 'default')
    variable_name = parameters.get('variable_name', 'web_text')
    attribute = parameters.get('attribute', 'text')
    wait_timeout = parameters.get('wait_timeout', 10)

    if not selector:
        raise ValueError("Seletor do elemento é obrigatório")

    context.log(f"📝 Obtendo {attribute} do elemento: {selector}")

    try:
        if not SELENIUM_AVAILABLE:
            raise RuntimeError("Selenium não está disponível")

        # Obter driver
        driver_manager = get_web_driver_manager()
        
        with driver_manager._lock:
            if session_name not in driver_manager.active_drivers:
                raise Exception(f"Sessão de browser '{session_name}' não encontrada")
            
            driver = driver_manager.active_drivers[session_name]

        # Parse do seletor e encontrar elemento
        by, value = WebElementSelector.parse_selector(selector)
        
        wait = WebDriverWait(driver, wait_timeout)
        element = wait.until(EC.presence_of_element_located((by, value)))

        # Obter texto/atributo baseado no tipo
        text = ""
        if attribute == 'text':
            text = element.text
        elif attribute == 'innerHTML':
            text = element.get_attribute('innerHTML')
        elif attribute == 'outerHTML':
            text = element.get_attribute('outerHTML')
        elif attribute == 'value':
            text = element.get_attribute('value') or ""
        else:
            text = element.get_attribute(attribute) or ""

        # Armazenar em variável
        context.set_variable(variable_name, text)

        context.log(f"✅ {attribute} obtido: {text[:100]}{'...' if len(text) > 100 else ''}")

        return {
            'selector': selector,
            'attribute': attribute,
            'text': text,
            'text_length': len(text) if text else 0,
            'variable_name': variable_name,
            'session_name': session_name,
            'status': 'success'
        }

    except TimeoutException:
        error_msg = f"Timeout ao aguardar elemento: {selector} ({wait_timeout}s)"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro ao obter texto: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_web_close_browser_activity(context, parameters: Dict[str, Any]):
    """Atividade para fechar browser (THREAD-SAFE)"""
    session_name = parameters.get('session_name', 'default')
    close_all = parameters.get('close_all', False)

    try:
        driver_manager = get_web_driver_manager()

        if close_all:
            driver_manager.close_all_drivers()
            context.log("🔒 Todos os browsers foram fechados")
            
            return {
                'session_name': 'all',
                'close_all': True,
                'active_sessions_closed': len(driver_manager.active_drivers),
                'status': 'success'
            }
        else:
            active_sessions = driver_manager.get_active_sessions()
            
            if session_name not in active_sessions:
                context.log(f"⚠️ Sessão '{session_name}' não existe ou já está fechada", "WARNING")
                return {
                    'session_name': session_name,
                    'close_all': False,
                    'was_active': False,
                    'status': 'skipped'
                }
            
            driver_manager.close_driver(session_name)
            context.log(f"🔒 Browser da sessão '{session_name}' foi fechado")
            
            return {
                'session_name': session_name,
                'close_all': False,
                'was_active': True,
                'remaining_sessions': len(driver_manager.get_active_sessions()),
                'status': 'success'
            }

    except Exception as e:
        error_msg = f"Erro ao fechar browser: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# Função para verificar disponibilidade do Selenium
def check_web_automation_requirements() -> Dict[str, bool]:
    """Verificar se as bibliotecas necessárias estão disponíveis"""
    return {
        'selenium': SELENIUM_AVAILABLE,
        'requests': REQUESTS_AVAILABLE,
        'chrome_driver': _check_chrome_driver(),
        'firefox_driver': _check_firefox_driver(),
        'edge_driver': _check_edge_driver()
    }

def _check_chrome_driver() -> bool:
    """Verificar se ChromeDriver está disponível"""
    try:
        from selenium.webdriver.chrome.service import Service
        from selenium import webdriver
        
        # Tentar criar um driver temporário
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=options)
        driver.quit()
        return True
    except Exception:
        return False

def _check_firefox_driver() -> bool:
    """Verificar se GeckoDriver está disponível"""
    try:
        from selenium import webdriver
        
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")
        
        driver = webdriver.Firefox(options=options)
        driver.quit()
        return True
    except Exception:
        return False

def _check_edge_driver() -> bool:
    """Verificar se EdgeDriver está disponível"""
    try:
        from selenium import webdriver
        
        options = webdriver.EdgeOptions()
        options.add_argument("--headless")
        
        driver = webdriver.Edge(options=options)
        driver.quit()
        return True
    except Exception:
        return False