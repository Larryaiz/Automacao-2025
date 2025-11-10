from behave import given, when, then
from selenium.webdriver import Edge
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

# utilitário: tenta encontrar um elemento por várias XPaths com polling (sem WebDriverWait)
def find_first(driver, xpaths, timeout=10, interval=0.5):
    end = time.time() + timeout
    while time.time() < end:
        for xp in xpaths:
            try:
                elems = driver.find_elements(By.XPATH, xp)
                if elems:
                    return elems[0]
            except Exception:
                continue
        time.sleep(interval)
    return None

@given("que o navegador Microsoft Edge está aberto no WhatsApp Web")
def step_open_whatsapp(context):
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    context.driver = Edge(options=options)
    context.driver.get("https://web.whatsapp.com/")

    print("⏳ Abrindo WhatsApp Web. Se precisar escanear o QR, faça agora no celular.")
    # tempo generoso pra carregar mensagens se já estiver logada (ajusta se quiser)
    time.sleep(10)
    print("🟢 Continuando execução (aumente sleep se a lista de chats ainda não carregou).")

@when('eu pesquisar pelo contato "{contato}"')
def step_search_contact(context, contato):
    driver = context.driver
    print(f"🔎 Procurando contato: {contato!r}")

    # possíveis XPaths para a caixa de busca / input contenteditable
    search_xpaths = [
        # tentativas comuns (ordem: mais prováveis primeiro)
        "//div[@contenteditable='true' and @data-tab='3']",
        "//div[@contenteditable='true' and @data-tab='1']",
        "//div[@contenteditable='true' and contains(@class,'copyable-text')]", 
        "//div[@contenteditable='true']"
    ]
    campo_busca = find_first(driver, search_xpaths, timeout=12)
    if not campo_busca:
        raise AssertionError("Não localizei a caixa de busca do WhatsApp Web. Abra o DevTools e inspecione.")
    print("📍 Caixa de busca localizada. Limpando e digitando o nome...")
    campo_busca.click()
    campo_busca.send_keys(Keys.CONTROL, "a")
    campo_busca.send_keys(Keys.DELETE)
    time.sleep(0.3)
    campo_busca.send_keys(contato)
    time.sleep(2)

    # procurar o span[@title=nome] — esse é o seletor mais direto para nomes exatos (contatos/grupos)
    contato_xpath_variants = [
        f"//span[@title={repr(contato)}]",  # exato
        f"//div[@role='option']//span[@title={repr(contato)}]",  # alternativa
        f"//div[contains(@class,'_2aBzC')]//span[@title={repr(contato)}]"  # fallback (classes mudam)
    ]
    contato_elem = find_first(driver, contato_xpath_variants, timeout=6)
    if not contato_elem:
        # debug: listar alguns títulos encontrados pra você comparar
        spans = driver.find_elements(By.XPATH, "//span[@title]")
        titles = [s.get_attribute("title") for s in spans[:30]]
        print("⚠️ Contato não encontrado. Alguns titles atuais (primeiros 30):")
        for t in titles:
            print("   -", t)
        raise AssertionError(f"Contato '{contato}' não encontrado. Verifique nome exato (copie o title do DevTools).")
    print("✅ Contato encontrado — clicando...")
    contato_elem.click()
    time.sleep(1.2)

@then('devo enviar a mensagem "{mensagem}"')
def step_send_message(context, mensagem):
    driver = context.driver
    print("✉️ Tentando localizar caixa de mensagem...")

    # possíveis XPaths da caixa de mensagem (vários porque muda)
    msg_xpaths = [
        "//div[@contenteditable='true' and @data-tab='10']",
        "//div[@contenteditable='true' and @data-tab='1']",
        "//div[@contenteditable='true' and @role='textbox']",
        "//div[@contenteditable='true' and contains(@class,'copyable-text')]" ,
        "//div[@contenteditable='true']"
    ]
    caixa_msg = find_first(driver, msg_xpaths, timeout=8)
    if not caixa_msg:
        raise AssertionError("Não encontrei a caixa de mensagem (contenteditable). Inspecione o DOM.")
    caixa_msg.click()
    time.sleep(0.2)
    caixa_msg.send_keys(mensagem)
    time.sleep(0.4)
    caixa_msg.send_keys(Keys.ENTER)
    print(f"✅ Mensagem enviada: {mensagem!r}")
    time.sleep(1)
    context.driver.quit()
